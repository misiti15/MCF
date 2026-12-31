"""B23 shared helpers: locked-block guard, Alpaca GET (market data + read-only reference lists), request log / cap / throttle,
trading calendar, lock-up day rule, name filters, LR8 cost lines. Keys come from the environment and are never printed. GET only.
Educational only - not financial advice."""
import os, re, threading, time
import numpy as np, pandas as pd, requests

D = os.environ.get("B23_DATA", "/tmp/claude-0/-home-user-MCF/74c4baf5-bb2c-50ec-b0b6-b333efb20b86/scratchpad/b23")
HERE = os.path.dirname(os.path.abspath(__file__)); RES = HERE + "/../results"
assert "/research/" not in os.path.abspath(D) and not os.path.abspath(D).startswith(os.path.abspath(HERE + "/../../../..") + "/"), "data never goes in the repo"
LOCK = ("2024-11-01", "2025-02-28")              # locked block: never read, never requested
FIRST = "2016-01-04"                             # first SIP session Alpaca serves
LAST = os.environ.get("B23_LAST", "2026-12-30")  # last finished session the pulls may use
IPO_A, IPO_B = "2016-02-01", "2026-06-30"        # first-trading-day range of the study
W = [("2016-01-01", "2024-10-31"), ("2025-03-01", LAST)]   # the two request windows around the locked block


# ---------------------------------------------------------------- locked-block guard
AFTER = "2025-03-03"                             # first session after the locked block (asserted against the calendar in the self-test)
NY = "America/New_York"


def _day(x):
    """New York calendar date of a date or stamp. A stamp that carries a time zone is converted first: 2025-03-01T00:30Z is a
    post-market print of Friday 2025-02-28 (locked), not March."""
    s = str(x)
    if len(s) <= 10: return s
    t = pd.Timestamp(s); return str((t.tz_convert(NY) if t.tzinfo is not None else t).date())


def guard(start, end=None):
    """Raise if the range start..end (dates or ISO stamps, read in New York time) touches the locked block 2024-11-01..2025-02-28."""
    a = _day(start); b = _day(end if end is not None else start)
    if a > b: raise ValueError(("bad range", a, b))
    if a <= LOCK[1] and b >= LOCK[0]: raise RuntimeError(f"LOCKED BLOCK requested: {a}..{b}")


def guard_dates(dates):
    """Raise if any date / stamp in the collection falls in the locked block (New York date)."""
    s = pd.Series([_day(x) for x in pd.unique(pd.Series(list(dates), dtype=object).astype(str))], dtype=object)
    bad = s[(s >= LOCK[0]) & (s <= LOCK[1])]
    if len(bad): raise RuntimeError(f"LOCKED BLOCK present: {bad.iloc[0]} (+{len(bad) - 1} more)")


def guard_intraday(start, end):
    """Intraday bars and quotes: both ends must be explicit stamps inside 04:00-20:00 New York time of a session outside the block."""
    for x in (start, end):
        t = pd.Timestamp(str(x))
        if len(str(x)) <= 10 or t.tzinfo is None: raise RuntimeError(f"intraday request needs explicit zoned stamps, got {x}")
        t = t.tz_convert(NY); m = t.hour * 60 + t.minute
        if not 240 <= m <= 1200 or t.dayofweek > 4: raise RuntimeError(f"intraday stamp outside 04:00-20:00 ET of a weekday: {x}")
    guard(start, end)


def split_range(a, b):
    """Cut a..b (dates) into the parts outside the locked block (and not after LAST). The second part starts at the first SESSION
    after the block (2025-03-03), never at 2025-03-01."""
    a, b = str(a)[:10], min(str(b)[:10], LAST); out = []
    if a < LOCK[0]: out.append((a, min(b, "2024-10-31")))
    if b > LOCK[1]: out.append((max(a, AFTER), b))
    return [(x, y) for x, y in out if x <= y]


# ---------------------------------------------------------------- network
H = {"APCA-API-KEY-ID": os.environ.get("ALPACA_API_KEY", ""), "APCA-API-SECRET-KEY": os.environ.get("ALPACA_SECRET_KEY", "")}
DATA = "https://data.alpaca.markets/v2/stocks/"; REF = "https://paper-api.alpaca.markets/v2/"; CA = "https://data.alpaca.markets/v1/corporate-actions"
L = threading.local(); N = [0]; _NL = threading.Lock()
SLOW = float(os.environ.get("B23_SLOW", "0"))          # seconds between requests (market-hours smoke tests: >= 1.5)
MAXREQ = int(os.environ.get("B23_MAXREQ", "0"))        # hard cap on the requests of THIS run (counted from process start; 0 = none)
LOG = D + "/reqlog.txt"


class RateLimited(RuntimeError): pass


def market_hours():
    """True on weekdays 09:25-16:05 ET (holidays count as open: the safe side)."""
    t = pd.Timestamp.now(tz=NY); return t.dayofweek < 5 and 565 <= t.hour * 60 + t.minute <= 965


def assert_closed():
    assert not market_hours(), "market hours (09:25-16:05 ET): bulk pulls run after 16:05 ET only"


def workers(n):
    """Parallel streams for a pull: n after hours, always 1 in slow mode."""
    return 1 if SLOW else n


def nreq():
    try:
        with open(LOG) as f: return sum(1 for _ in f)
    except FileNotFoundError: return 0


def _gate():
    """Checked before EVERY request: market hours need slow mode (>= 1.5 s gap AND a request cap); the cap counts this run only;
    the gap is kept with a file lock so that several processes cannot beat it."""
    if market_hours() and not (SLOW >= 1.5 and MAXREQ > 0):
        raise SystemExit("market hours (09:25-16:05 ET): stopped cleanly. Bulk pulls run after 16:05 ET; smoke tests need B23_SLOW>=1.5 and B23_MAXREQ>0")
    with _NL:
        if MAXREQ and N[0] >= MAXREQ: raise SystemExit(f"request cap {MAXREQ} of this run reached")
        N[0] += 1
    if SLOW:
        import fcntl
        os.makedirs(D, exist_ok=True)
        with open(D + "/.gap", "a+") as f:
            fcntl.flock(f, fcntl.LOCK_EX); f.seek(0); t = float(f.read() or 0); w = t + SLOW - time.time()
            if w > 0: time.sleep(w)
            f.seek(0); f.truncate(); f.write(repr(time.time())); f.flush()
    os.makedirs(D, exist_ok=True)
    with open(LOG, "a") as f: f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {os.getpid()}\n")


def get(u, p):
    """One GET. Every request is logged (time, process id; no keys, no parameters) to reqlog.txt in the scratch folder.
    429: waits Retry-After (else 15 s doubling to 160 s), about 10 minutes in all, then raises RateLimited."""
    assert u.startswith((DATA, REF, CA)), u
    if not hasattr(L, "s"): L.s = requests.Session(); L.s.headers.update(H)
    err = None; waited = 0.0; a = 0
    while a < 6:
        _gate()
        try:
            r = L.s.get(u, params=p, timeout=60)
            if r.status_code == 429:
                if waited >= 600: raise RateLimited(f"429 for {int(waited)} s on {u.split('/v')[-1][:40]}")
                try: w = float(r.headers.get("Retry-After", ""))
                except ValueError: w = 15.0 * 2 ** min(int(waited // 60), 4)
                w = min(max(w, 1.0), 160.0); time.sleep(w); waited += w; continue
            if r.status_code in (400, 401, 403, 404, 422): raise ValueError(f"{r.status_code} {r.text[:200]}")
            r.raise_for_status(); return r.json()
        except (ValueError, RateLimited): raise
        except Exception as e: err = e; a += 1; time.sleep(2.0 ** a)
    raise RuntimeError("request failed 6 times: " + repr(err)[:200])


INTRADAY = ("Min", "Hour", "T", "H")


def pages(kind, syms, start, end, cap=None, **k):
    """All pages of bars / quotes for a list of symbols: {symbol: rows}. Refuses the locked block; intraday timeframes and quotes
    need explicit zoned stamps inside 04:00-20:00 ET (guard_intraday); every returned row stamp is re-checked."""
    if kind != "bars" or str(k.get("timeframe", "")).endswith(INTRADAY): guard_intraday(start, end)
    else: guard(start, end)
    p = dict(symbols=",".join(syms), start=start, end=end, feed="sip", limit=10000); p.update(k); out = {}; n = 0
    while True:
        j = get(DATA + kind, p)
        for s, v in (j.get(kind) or {}).items(): out.setdefault(s, []).extend(v)
        n += 1; p["page_token"] = j.get("next_page_token")
        if not p["page_token"] or (cap and n >= cap): break
    guard_dates([x["t"] for v in out.values() for x in (v[0], v[-1])] or ["2000-01-01"]); return out


def live(rows):
    """Drop placeholder bars. As-traded requests return flat zero-volume bars (v = 0, n = 0) on a reused ticker before its new owner
    lists and after an old owner left (measured 2026-12-31: S, AI, CART, CHK, VAL, DOW, HTZ). A bar without a trade is no bar."""
    return [b for b in rows if b.get("v", 0) > 0 and b.get("n", 1) > 0]


def run_parts(tag, jobs, fn, cols, threads=16):
    """Checkpointed pull: jobs = [(key, payload)]; fn(payload) -> rows. One parquet part per job in <data>/parts/<tag>/; finished
    parts are skipped on restart, so a failure never costs the requests already made."""
    import hashlib
    from concurrent.futures import ThreadPoolExecutor
    d = f"{D}/parts/{tag}"; os.makedirs(d, exist_ok=True); done = [0]

    def one(j):
        f = f"{d}/{hashlib.md5(repr(j[0]).encode()).hexdigest()[:16]}.parquet"
        if not os.path.exists(f): pd.DataFrame(fn(j[1]), columns=cols).to_parquet(f + ".tmp"); os.replace(f + ".tmp", f)
        done[0] += 1
        if done[0] % 50 == 0: print(tag, done[0], len(jobs), "requests this run", N[0], flush=True)
        return f
    with ThreadPoolExecutor(workers(threads)) as ex: F = list(ex.map(one, jobs))
    P = [x for x in (pd.read_parquet(f) for f in F) if len(x)]
    return pd.concat(P, ignore_index=True) if P else pd.DataFrame(columns=cols)


def actions(types, start, end, symbols=None):
    """Alpaca /v1/corporate-actions rows per type: {type: [rows]}. Announcement lists only (no prices). Refuses the locked block."""
    guard(start, end); p = dict(types=types, start=start, end=end, limit=1000); out = {}
    if symbols: p["symbols"] = ",".join(symbols)
    while True:
        j = get(CA, p)
        for t, v in (j.get("corporate_actions") or {}).items(): out.setdefault(t, []).extend(v)
        p["page_token"] = j.get("next_page_token")
        if not p["page_token"]: return out


# ---------------------------------------------------------------- monthly scan (first bar / reuse of a ticker), shared by s0_dead.py and s1_list.py
SEG_COLS = ["sym", "seg", "m0", "m1", "nmon", "maxdv", "jump"]


def _mi(m): return int(m[:4]) * 12 + int(m[5:7])


def segments(months, dv, vw):
    """Split one ticker's monthly raw bars into runs without a missing calendar month (the locked-block hole 2024-11..2025-02 is not
    a gap). A new run = the ticker went away and came back: a reused ticker or a relisting. jump = first month inside a run whose
    dollar volume is >= 20x the median of the 6 months before it AND whose average price moved >= 3x either way: a ticker that may
    have been handed to another company with no gap (flag only). Prices are used for nothing else and are not kept."""
    out = []; a = 0
    for i in range(1, len(months) + 1):
        if i == len(months) or (_mi(months[i]) - _mi(months[i - 1]) > 1 and not (months[i - 1] == "2024-10" and months[i] == "2025-03")):
            j = ""
            for k in range(a + 6, i):
                r = vw[k] / vw[k - 1] if vw[k - 1] > 0 else 1
                if dv[k] >= 20 * float(np.median(dv[k - 6:k])) and (r >= 3 or r <= 1 / 3): j = months[k]; break
            out.append((len(out), months[a], months[i - 1], i - a, float(max(dv[a:i])), j)); a = i
    return out


def scan_months(syms, windows=None, asof="-"):
    """Monthly raw SIP bars for a list of tickers -> rows (sym, seg, m0, m1, nmon, maxdv, jump).
    asof="-" (default) = NO symbol mapping: every ticker exactly as it traded, so a company is found under the ticker it LISTED with
    and a reused ticker shows one run per owner. asof=None = Alpaca's mapping as of today: a renamed company's whole history under
    its current ticker (used only to tell a ticker change from a new listing). Only month stamps, dollar volume and the jump flag
    leave this function."""
    z = {}; k = dict(timeframe="1Month", adjustment="raw")
    if asof: k["asof"] = asof
    for a, b in windows or W:
        for s, v in pages("bars", syms, a, b, **k).items(): z.setdefault(s, []).extend(v)
    return month_rows(z)


def month_rows(z):
    """{ticker: monthly bars} -> run rows. Zero-volume placeholder months are dropped first, so a reused ticker splits into runs."""
    r = []
    for s, v in z.items():
        v = sorted(live(v), key=lambda x: x["t"]); m = [x["t"][:7] for x in v]
        if not v: continue
        r += [(s,) + g for g in segments(m, [x["vw"] * x["v"] for x in v], [x["vw"] for x in v])]
    return r


# ---------------------------------------------------------------- calendar
def sessions():
    """Trading sessions 2016-01-04..2027-01 from Alpaca /v2/calendar (2 requests, cached): date, half (early close), b (0 before the
    locked block, 1 after). Dates inside the locked block are never requested and are absent."""
    f = D + "/sessions.parquet"
    if os.path.exists(f): return pd.read_parquet(f)
    r = []
    for b, (x, y) in enumerate([("2016-01-01", "2024-10-31"), ("2025-03-01", "2027-01-31")]):
        guard(x, y); r += [(c["date"], c["close"] != "16:00", b) for c in get(REF + "calendar", dict(start=x, end=y))]
    s = pd.DataFrame(r, columns=["date", "half", "b"]); s = s[s.date >= FIRST].reset_index(drop=True); guard_dates(s.date)
    os.makedirs(D, exist_ok=True); s.to_parquet(f); return s


class Cal:
    def __init__(self):
        s = sessions(); self.d = s.date.to_numpy(); self.b = s.b.to_numpy(); self.half = set(s.date[s.half]); self.ix = {x: i for i, x in enumerate(self.d)}

    def on_or_after(self, day):
        """First session >= day, or None when day sits in the locked block / past the calendar."""
        day = str(day)[:10]
        if LOCK[0] <= day <= LOCK[1]: return None
        i = int(np.searchsorted(self.d, day)); return self.d[i] if i < len(self.d) else None

    def shift(self, day, k):
        """Session k steps from session `day`; None if that would cross the locked block or leave the calendar."""
        i = self.ix[day] + k
        return self.d[i] if 0 <= i < len(self.d) and self.b[i] == self.b[self.ix[day]] else None

    def window(self, day, lo, hi):
        """Sessions day+lo..day+hi (inclusive), or None if any of them is across the locked block, off the calendar or after LAST."""
        a, z = self.shift(day, lo), self.shift(day, hi)
        if a is None or z is None or z > LAST: return None
        return list(self.d[self.ix[a]:self.ix[z] + 1])


LOCKUP_DAYS = 180


def lockup_day(first_day, cal, days=LOCKUP_DAYS):
    """THE RULE: first trading day + 180 calendar days; if that date is not a trading session, the next session.
    (Lock-ups run 180 days from the prospectus date = the evening before the first trade, so this is the first session on which
    insiders may sell.) Returns (session or None, reason). days = 150 / 210 give the two placebo days (C07, C08), same rule."""
    t = str((pd.Timestamp(first_day) + pd.Timedelta(days=days)).date())
    if LOCK[0] <= t <= LOCK[1]: return None, "lock-up day in the locked block"
    s = cal.on_or_after(t)
    if s is None: return None, "past the calendar"
    if cal.b[cal.ix[s]] != (0 if t < LOCK[0] else 1): return None, "rolls into the locked block"
    return s, ""


# ---------------------------------------------------------------- name filters
# B19 s2_elig name filter (funds, notes, units, preferreds), widened for listing-type work
FUND = r"\bETF|\bETN|\bFund|Exchange[- ]Traded|ProShares|iShares|Direxion|SPDR|Invesco|VanEck|Vanguard|WisdomTree|Index\b|\b[23]x\b|-?[123]X |UltraPro|UltraShort|\bBull\b|\bBear\b|Global X|First Trust .*(?:Index|Portfolio)|GraniteShares|T-REX|Defiance|YieldMax|Grayscale|Bitcoin Trust|Gold Trust|Silver Trust|\bVIX\b|\biPath\b|MicroSectors|Preferred"
FUND2 = r"\bNotes?\b|Debentures?|\bBonds?\b|% |Depositary Shares?,? (?:each )?[Rr]epresenting .*(?:Preferred|Interest in)|Preference|Trust Preferred|Cumulative|Perpetual|Subordinated|Senior (?:Notes?|Loan|Floating|Income|Secured|Unsecured)|Municipal|Closed[- ]End|\bPortfolio\b|\bStrategy (?:Fund|ETF|Shares|Portfolio|Trust)|Strategic Income|Term Trust|Income Trust|Opportunit(?:y|ies) (?:Fund|Trust)|Tracking|\bETRACS\b|Innovator .*(?:ETF|Buffer)|Roundhill|Pacer .*ETF|AdvisorShares|Simplify .*ETF|Amplify .*ETF|PIMCO|BlackRock .*Trust|Nuveen|Eaton Vance|Tortoise|Franklin .*(?:Trust|ETF)|JPMorgan .*(?:ETF|Income)|Dimensional|Schwab .*ETF|Fidelity .*ETF|\bLeveraged|\bInverse|Daily (?:Target|Long|Short)|Option Income|Covered Call|Buffer|Treasury (?:Bond|ETF|Bill|Fund|Index|Obligations|Floating|Inflation)|Treasur(?:y|ies) \d|Contingent Value|\bCVR\b|Subscription (?:Rights?|Receipts?)|When[- ]Issued|Liquidating|Royalty Trust"
UNIT = r"Warrants?\b|\bUnits?\b|(?<!the )\bRights?\b|\bWts?\b"
LP = r"Common Units|Limited Partner|\bL\.?P\.?\b"       # partnership "units" are the ordinary equity of an MLP, not a SPAC unit
SPAC = r"Acquisition|Blank Check|\bSPAC\b|Merger (?:Corp|Sub)"
ADR = r"American Depositary|\bADS\b|\bADSs\b|\bADR\b"
# operating companies the fund words would still remove (checked by hand on the cached asset list 2026-12-31; name only, no outcome)
KEEP = "PATH ENVX UCTT RLX AMX BBD BAK IVZ IVR WT APTS ET PAA PAGP SUN BPY MSDL AMPY MSTR ASPS CPSS AVAT".split()
# listings known to be DIRECT listings (no new shares sold, usually no standard 180-day lock-up). From memory, incomplete: flagged and kept apart.
DIRECT = "SPOT WORK ASAN PLTR RBLX COIN SQSP AMPL WRBY ZIP THRY WTRE SRFM BGXX".split()


def name_class(name, sym=""):
    """'' (ordinary share by name), or fund / unit / spac / noname. Name only: imperfect, see list_method.md."""
    if not isinstance(name, str) or not name.strip(): return "noname"
    if sym in KEEP: return ""
    lp = bool(re.search(LP, name)) and not re.search(r"Warrants?\b|(?<!the )\bRights?\b|\bWts?\b", name, re.I)
    if re.search(UNIT, name, re.I) and not lp: return "unit"
    if re.search(FUND, name, re.I) or re.search(FUND2, name): return "fund"
    if re.search(SPAC, name, re.I): return "spac"
    return ""


def is_adr(name):
    """Name says American Depositary Shares / ADS / ADR (a foreign company's US listing; flag only, never a filter)."""
    return isinstance(name, str) and bool(re.search(ADR, name))


# ---------------------------------------------------------------- LR8 cost lines (config/default.yaml live_model; same lines as B19 score.py / B22 lib.py)
SEC, TAF, CAT = 20.60e-6, 0.000195, 0.00005


def leg_cost_bp(px, half_in_bp=0.0, half_out_bp=0.0):
    """LR8 round trip of one leg in bp at raw price px: entry 1 bp, market exit max(1 cent, 1 bp), fees;
    a measured half-spread replaces the entry / exit line where it is larger. Costs are always in."""
    fees = 1e4 * (SEC + (TAF + 2 * CAT) / px)
    return np.maximum(1.0, half_in_bp) + np.maximum(np.maximum(100.0 / px, 1.0), half_out_bp) + fees


if __name__ == "__main__":
    for a, b in (("2024-10-30", "2024-11-01"), ("2024-12-01", "2024-12-02"), ("2025-02-28", "2025-03-03"), ("2025-03-01T00:30:00Z", "2025-03-01T00:40:00Z")):
        try: guard(a, b); raise SystemExit("guard failed " + a)
        except RuntimeError: pass
    try: guard_dates(["2025-03-03", "2025-03-01T00:30:00Z"]); raise SystemExit("guard_dates failed")
    except RuntimeError: pass
    for a, b in (("2025-03-03", "2025-03-04"), ("2025-03-03T09:30:00-05:00", "2025-03-03T21:00:00-05:00"), ("2025-02-28T15:00:00-05:00", "2025-02-28T15:10:00-05:00"), ("2025-03-01T00:30:00Z", "2025-03-03T15:00:00Z")):
        try: guard_intraday(a, b); raise SystemExit("intraday guard failed " + a)
        except RuntimeError: pass
    guard_intraday("2025-03-03T04:00:00-05:00", "2025-03-03T15:59:00-05:00"); guard("2024-10-01", "2024-10-31"); guard("2025-03-01", "2025-03-05"); guard("2024-10-31T04:00:00Z"); guard("2025-03-03T05:00:00Z")
    assert split_range("2024-06-01", "2025-06-01") == [("2024-06-01", "2024-10-31"), (AFTER, "2025-06-01")]
    if os.path.exists(D + "/sessions.parquet"): c = Cal(); assert c.on_or_after("2025-03-01") == AFTER and c.d[c.ix[AFTER] - 1] == "2024-10-31"
    assert [len(live([dict(v=0, n=0), dict(v=5, n=1), dict(v=7, n=0)]))] == [1]
    z = dict(X=[dict(t=f"{y}-{m:02d}-01T04:00:00Z", v=(0 if (y, m) in ((2020, 7), (2020, 8)) else 10), n=1, vw=5.0) for y in (2020,) for m in range(1, 13)])
    assert [(r[1], r[2], r[3]) for r in month_rows(z)] == [(0, "2020-01", "2020-06"), (1, "2020-09", "2020-12")], month_rows(z)
    assert name_class("Kimbell Royalty Partners, LP Common Units representing Limited Partner Interests") == "" and name_class("Foo Acquisition Corp Units") == "unit" and name_class("Amplify Energy Corp.") == ""
    assert name_class("Amplify High Income ETF") == "fund" and name_class("Bar Corp Warrants") == "unit" and name_class("Foo L.P. Warrants") == "unit" and is_adr("Baz Ltd American Depositary Shares") and not is_adr("Baz Inc")
    px = np.array([5.0, 20.0, 150.0]); assert np.allclose(leg_cost_bp(20.0), 1 + 5 + 1e4 * (SEC + (TAF + 2 * CAT) / 20)) and (leg_cost_bp(px, 8, 8) >= leg_cost_bp(px)).all()
    try:
        from mcf import costs
        print("mcf.costs present:", [n for n in dir(costs) if "cost" in n.lower()][:6])
    except Exception as e: print("mcf.costs not importable here:", repr(e)[:60])
    print("lib self-test ok: guard (incl. 2025-03-01T00:30Z), intraday guard, split_range", split_range("2024-06-01", "2025-06-01"), "placeholder bars, name filter; requests logged", nreq())
