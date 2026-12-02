"""ROUND 6: Alpaca SIP historical trades + quotes (GET only) -> 1-minute order-flow features, raw ticks discarded.

Per (symbol, ET date) the regular session 09:30-16:00 is fetched in parallel half-hour windows (paginated), parsed
straight into numpy arrays and reduced to 390 one-minute rows. Nothing raw is written to disk.

Quote rules: NBBO updates with bid>0, ask>0, ask>=bid (crossed quotes dropped).
OFI (Cont, Kukanov & Stoikov 2014) per NBBO update n:
  e_n = 1[b_n>=b_{n-1}] q^b_n - 1[b_n<=b_{n-1}] q^b_{n-1} - 1[a_n<=a_{n-1}] q^a_n + 1[a_n>=a_{n-1}] q^a_{n-1}
Trade sign: Lee-Ready against the NBBO prevailing STRICTLY BEFORE the trade timestamp (quote t < trade t), tick test
at the mid; trades whose conditions mark them as non-regular (opening/closing/derived/average-price/out-of-sequence/
extended-hours prints) are dropped.
Per minute m (covering [09:30+m, 09:31+m)) all features use only events inside the minute; the execution quote 'q1_*'
of minute m is the NBBO prevailing at (minute start + 1 s), i.e. a decision made at the close of minute m-1 trades at
the first quote state 1 s later (no trade print of the minute is used for the decision that trades on it).
Educational only - not financial advice."""
import os, time, concurrent.futures as cf
import numpy as np, pandas as pd, requests, orjson

H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
URL = "https://data.alpaca.markets/v2/stocks/{sym}/{kind}"
LOCK = ("2024-11-01", "2025-02-28")
BAD_TC = set("BCGHLMNOPQRTUVWZ4567 9".replace(" ", "")) | {"6"}
_S = requests.Session(); _S.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=96, max_retries=3))
COLS = ["n_q", "ofi", "depth", "qimb", "micro", "spr", "spr_mean", "mid", "q1_bid", "q1_ask", "bid_max", "bid_min",
        "ask_max", "ask_min", "vol", "bvol", "svol", "n_t", "vwap"]


def _ns(ts):
    return np.array(ts, dtype="datetime64[ns]").astype(np.int64)


def _window(sym, kind, s, e):
    out = []; tok = None
    while True:
        p = {"start": s, "end": e, "limit": 10000, "feed": "sip"}
        if tok:
            p["page_token"] = tok
        for att in range(6):
            try:
                r = _S.get(URL.format(sym=sym, kind=kind), headers=H, params=p, timeout=60)
                if r.status_code == 429:
                    time.sleep(2 + 3 * att); continue
                r.raise_for_status(); break
            except requests.RequestException:
                time.sleep(2 + 3 * att)
        else:
            raise RuntimeError(f"fetch failed {sym} {kind} {s}")
        j = orjson.loads(r.content)
        rows = j.get(kind) or []
        if kind == "quotes":
            if rows:
                out.append((_ns([q["t"][:26].rstrip("Z") for q in rows]),
                            np.array([[q["bp"], q["bs"], q["ap"], q["as"]] for q in rows], float)))
        else:
            if rows:
                ok = [not (set(t.get("c") or []) & BAD_TC) for t in rows]
                out.append((_ns([t["t"][:26].rstrip("Z") for t in rows]), np.array([[t["p"], t["s"]] for t in rows], float),
                            np.array(ok)))
        tok = j.get("next_page_token")
        if not tok:
            return out


def fetch_day(sym, day, ex):
    """returns (quotes_t, quotes[bp,bs,ap,as]), (trades_t, trades[p,s]) for 09:30-16:00 ET; quotes start 09:29:00."""
    assert not (LOCK[0] <= str(day) <= LOCK[1]), "locked block"
    o = pd.Timestamp(f"{day} 09:30", tz="America/New_York").tz_convert("UTC")
    edges = [o + pd.Timedelta(minutes=15 * i) for i in range(27)]
    qwin = [(edges[0] - pd.Timedelta(minutes=1), edges[1])] + [(edges[i], edges[i + 1]) for i in range(1, 26)]
    twin = [(edges[i], edges[i + 1]) for i in range(26)]
    f = lambda w: w.strftime("%Y-%m-%dT%H:%M:%SZ")
    qf = [ex.submit(_window, sym, "quotes", f(a), f(b)) for a, b in qwin]
    tf = [ex.submit(_window, sym, "trades", f(a), f(b)) for a, b in twin]
    q = [x for fu in qf for x in fu.result()]; t = [x for fu in tf for x in fu.result()]
    qt = np.concatenate([x[0] for x in q]) if q else np.zeros(0, np.int64)
    qv = np.concatenate([x[1] for x in q]) if q else np.zeros((0, 4))
    tt = np.concatenate([x[0] for x in t]) if t else np.zeros(0, np.int64)
    tv = np.concatenate([x[1] for x in t]) if t else np.zeros((0, 2))
    tok = np.concatenate([x[2] for x in t]) if t else np.zeros(0, bool)
    oq = np.argsort(qt, kind="stable"); ot = np.argsort(tt, kind="stable")
    return o.value, qt[oq], qv[oq], tt[ot], tv[ot], tok[ot]


def aggregate(o_ns, qt, qv, tt, tv, tok):
    """-> DataFrame 390 x COLS (float64)."""
    M = 390; MIN = 60_000_000_000
    R = np.full((M, len(COLS)), np.nan)
    good = (qv[:, 0] > 0) & (qv[:, 2] > 0) & (qv[:, 2] >= qv[:, 0]) & (qv[:, 1] >= 0) & (qv[:, 3] >= 0)
    qt, qv = qt[good], qv[good]
    if len(qt) < 50:
        return pd.DataFrame(R, columns=COLS)
    b, bs, a, as_ = qv[:, 0], qv[:, 1], qv[:, 2], qv[:, 3]
    e = np.zeros(len(b))
    e[1:] = ((b[1:] >= b[:-1]) * bs[1:] - (b[1:] <= b[:-1]) * bs[:-1]
             - (a[1:] <= a[:-1]) * as_[1:] + (a[1:] >= a[:-1]) * as_[:-1])
    mid = (a + b) / 2; sprb = (a - b) / mid * 1e4
    dep = bs + as_; dd = np.where(dep > 0, dep, np.nan)
    qimb = (bs - as_) / dd; micro = ((b * as_ + a * bs) / dd - mid) / mid * 1e4
    mi = (qt - o_ns) // MIN
    ins = (mi >= 0) & (mi < M)
    idx = mi[ins].astype(int)
    cnt = np.bincount(idx, minlength=M).astype(float)
    R[:, 0] = cnt
    R[:, 1] = np.bincount(idx, weights=e[ins], minlength=M)
    with np.errstate(invalid="ignore", divide="ignore"):
        R[:, 2] = np.bincount(idx, weights=dep[ins], minlength=M) / cnt
        R[:, 6] = np.bincount(idx, weights=sprb[ins], minlength=M) / cnt
    # last quote state of each minute (prevailing at minute end)
    ends = o_ns + (np.arange(M) + 1) * MIN
    li = np.searchsorted(qt, ends, side="left") - 1
    okl = li >= 0
    R[okl, 3] = qimb[li[okl]]; R[okl, 4] = micro[li[okl]]; R[okl, 5] = sprb[li[okl]]; R[okl, 7] = mid[li[okl]]
    # execution quote: prevailing at minute start + 1 s
    st1 = o_ns + np.arange(M) * MIN + 1_000_000_000
    ji = np.searchsorted(qt, st1, side="right") - 1
    okj = ji >= 0
    R[okj, 8] = b[ji[okj]]; R[okj, 9] = a[ji[okj]]
    # within-minute extremes of bid / ask (for bracket exits); include prevailing quote at minute start
    s0 = np.searchsorted(qt, o_ns + np.arange(M) * MIN, side="left")
    for m in range(M):
        lo = max(s0[m] - 1, 0); hi = s0[m + 1] if m + 1 < M else np.searchsorted(qt, ends[-1], side="left")
        if hi > lo:
            R[m, 10] = b[lo:hi].max(); R[m, 11] = b[lo:hi].min(); R[m, 12] = a[lo:hi].max(); R[m, 13] = a[lo:hi].min()
    # trades
    if len(tt):
        tt, tv = tt[tok], tv[tok]
        ti = (tt - o_ns) // MIN; okt = (ti >= 0) & (ti < M) & (tv[:, 1] > 0)
        tt, tv, ti = tt[okt], tv[okt], ti[okt].astype(int)
        qi = np.searchsorted(qt, tt, side="left") - 1          # quote strictly before the trade
        hq = qi >= 0
        m_ = np.where(hq, mid[np.clip(qi, 0, None)], np.nan)
        p = tv[:, 0]; s = tv[:, 1]
        sign = np.sign(p - m_); sign[~np.isfinite(sign)] = 0
        dp = np.sign(np.diff(p, prepend=p[0]))
        # tick test with carry-forward of last non-zero price change
        lastnz = pd.Series(np.where(dp != 0, dp, np.nan)).ffill().fillna(0).to_numpy()
        sign = np.where(sign == 0, lastnz, sign)
        R[:, 14] = np.bincount(ti, weights=s, minlength=M)
        R[:, 15] = np.bincount(ti, weights=s * (sign > 0), minlength=M)
        R[:, 16] = np.bincount(ti, weights=s * (sign < 0), minlength=M)
        R[:, 17] = np.bincount(ti, minlength=M)
        with np.errstate(invalid="ignore", divide="ignore"):
            R[:, 18] = np.bincount(ti, weights=s * p, minlength=M) / R[:, 14]
    return pd.DataFrame(R, columns=COLS)


if __name__ == "__main__":
    import sys
    with cf.ThreadPoolExecutor(52) as ex:
        for sym in sys.argv[2:]:
            t0 = time.time(); r = fetch_day(sym, sys.argv[1], ex); t1 = time.time()
            df = aggregate(*r)
            print(sym, len(r[1]), "quotes", len(r[3]), "trades", round(t1 - t0, 1), "s fetch", round(time.time() - t1, 1), "s agg")
            print(df.iloc[[0, 1, 100, 389]].round(3).to_string())
