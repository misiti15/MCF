"""B22 shared helpers: locked-block guard, Alpaca GET (market data + read-only reference lists), calendar, symbol sets.
Keys come from the environment and are never printed. GET only. Educational only - not financial advice."""
import os, threading, time
import numpy as np, pandas as pd, requests

D = os.environ.get("B22_DATA", "/tmp/claude-0/-home-user-MCF/b85be902-da4e-5d39-be2d-5047d6687d01/scratchpad/b22")
HERE = os.path.dirname(os.path.abspath(__file__)); RES = HERE + "/../results"
LOCK = ("2024-11-01", "2025-02-28")
LAST = "2026-12-30"


def guard(start, end=None):
    """Raise if the range start..end (dates or ISO stamps) touches the locked block 2024-11-01..2025-02-28."""
    a = str(start)[:10]; b = str(end if end is not None else start)[:10]
    if a > b: raise ValueError(("bad range", a, b))
    if a <= LOCK[1] and b >= LOCK[0]: raise RuntimeError(f"LOCKED BLOCK requested: {a}..{b}")


def guard_dates(dates):
    """Raise if any date in the collection falls in the locked block."""
    s = pd.Series(pd.unique(pd.Series(dates).astype(str).str[:10]))
    bad = s[(s >= LOCK[0]) & (s <= LOCK[1])]
    if len(bad): raise RuntimeError(f"LOCKED BLOCK present: {bad.iloc[0]} (+{len(bad) - 1} more)")


def split_range(a, b):
    """Cut a..b into the parts outside the locked block."""
    out = []
    if a < LOCK[0]: out.append((a, min(b, "2024-10-31")))
    if b > LOCK[1]: out.append((max(a, "2025-03-01"), b))
    return [(x, y) for x, y in out if x <= y]


# ---------------------------------------------------------------- network
H = {"APCA-API-KEY-ID": os.environ.get("ALPACA_API_KEY", ""), "APCA-API-SECRET-KEY": os.environ.get("ALPACA_SECRET_KEY", "")}
DATA = "https://data.alpaca.markets/v2/stocks/"; REF = "https://paper-api.alpaca.markets/v2/"
L = threading.local(); N = [0]


def market_hours():
    t = pd.Timestamp.now(tz="America/New_York"); return t.dayofweek < 5 and 565 <= t.hour * 60 + t.minute <= 965


def get(u, p):
    if not hasattr(L, "s"): L.s = requests.Session(); L.s.headers.update(H)
    err = None
    for a in range(8):
        try:
            r = L.s.get(u, params=p, timeout=60); N[0] += 1
            if r.status_code == 429: time.sleep(5 * (a + 1)); continue
            if r.status_code in (400, 403, 404, 422): raise ValueError(f"{r.status_code} {r.text[:200]}")
            r.raise_for_status(); return r.json()
        except ValueError: raise
        except Exception as e: err = e; time.sleep(1.5 ** a)
    raise RuntimeError(repr(err)[:200])


def pages(kind, syms, start, end, cap=None, **k):
    """All pages of bars / quotes for a list of symbols: {symbol: rows}. Refuses the locked block."""
    guard(start, end)
    p = dict(symbols=",".join(syms), start=start, end=end, feed="sip", limit=10000, **k); out = {}; n = 0
    while True:
        j = get(DATA + kind, p)
        for s, v in (j.get(kind) or {}).items(): out.setdefault(s, []).extend(v)
        n += 1; p["page_token"] = j.get("next_page_token")
        if not p["page_token"] or (cap and n >= cap): return out


def expiries(sym, a, b, lo=None, hi=None):
    """Distinct expiry dates of listed call contracts (expired and live) on one underlying, a..b. Dates only. Refuses the locked block."""
    guard(a, b); out = {}
    for st in ("inactive", "active"):
        p = dict(underlying_symbols=sym, status=st, expiration_date_gte=a, expiration_date_lte=b, type="call", limit=10000)
        if lo is not None: p["strike_price_gte"] = f"{lo:.2f}"; p["strike_price_lte"] = f"{hi:.2f}"
        while True:
            j = get(REF + "options/contracts", p)
            for c in j.get("option_contracts") or []: out[c["expiration_date"]] = out.get(c["expiration_date"], 0) + 1
            p["page_token"] = j.get("next_page_token")
            if not p["page_token"]: break
    guard_dates(list(out) or ["2000-01-01"]); return out


# ---------------------------------------------------------------- symbol sets (PREREG sections 2 and 9)
INDEX = ["SPY", "QQQ", "IWM"]; SECTOR = ["XLK", "XLF", "XLE", "XLI", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"]
CBLOCK = ["GLD", "SLV", "TLT", "USO", "UNG"]
WAVE1 = ["NVDA", "TSLA", "AAPL", "AMZN", "META", "MSFT", "GOOGL", "AVGO"]; WAVE2 = ["AMD", "MU", "INTC"]
EV1, EV2 = "2026-02-02", "2026-07-13"
HALF = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29",
        "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03",
        "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
# B19 s2_elig name filter (funds, notes, units, preferreds) and share-class map
FUND = r"\bETF|\bETN|\bFund|Exchange[- ]Traded|ProShares|iShares|Direxion|SPDR|Invesco|VanEck|Vanguard|WisdomTree|Index\b|\b[23]x\b|-?[123]X |UltraPro|UltraShort|\bBull\b|\bBear\b|Global X|First Trust .*(?:Index|Portfolio)|GraniteShares|T-REX|Defiance|YieldMax|Grayscale|Bitcoin Trust|Gold Trust|Silver Trust|\bVIX\b|\biPath\b|MicroSectors|Warrant|\bUnits?\b|\bRights?\b|Preferred"
KEEP = "PATH ENVX UCTT RLX AMX BBD BAK IVZ IVR WT APTS ET PAA PAGP SUN BPY".split()
DROP = "TVIX XIV ZIV UGAZ DGAZ UWTI DWTI FLGE RSX AMJ ARKB BIVV CSJ CIU SCPB IBDP IBDQ IBTD IBTE BSCO BSCP BSCQ BSJP PIN POTX JAGG TSNU OEG MOON HTA".split()
CLS = {"GOOG": "GOOGL", "BRK.A": "BRK.B", "FOX": "FOXA", "NWS": "NWSA", "UA": "UAA", "ZG": "Z", "HEI.A": "HEI", "LBTYK": "LBTYA", "RDS.B": "RDS.A", "BELFA": "BELFB", "BH.A": "BH", "TMH": "TM"}

# LR8 cost lines (config/default.yaml live_model; checked against mcf.costs.lot_costs in build_panel.py selftest)
SEC, TAF, CAT = 20.60e-6, 0.000195, 0.00005


def leg_cost_bp(px, half_in_bp=0.0, half_out_bp=0.0):
    """LR8 round trip of one leg in bp at raw price px: entry 1 bp, market exit max(1 cent, 1 bp), fees;
    the measured half-spread replaces the entry / exit line where it is larger."""
    fees = 1e4 * (SEC + (TAF + 2 * CAT) / px)
    return np.maximum(1.0, half_in_bp) + np.maximum(np.maximum(100.0 / px, 1.0), half_out_bp) + fees


def third_fridays(a="2016-01-01", b="2026-12-31"):
    d = pd.date_range(a, b, freq="WOM-3FRI"); return set(d.strftime("%Y-%m-%d"))
