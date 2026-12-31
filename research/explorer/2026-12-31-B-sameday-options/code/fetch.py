"""B22 data pulls (Alpaca GET only; every call passes lib.guard, which raises on the locked block 2024-11-01..2025-02-28).
  python fetch.py rank     assets list, dead-ticker search and raw daily bars of all US equities for the two ranking windows
  python fetch.py daily    raw + split-adjusted daily bars for the study symbols
  python fetch.py bars     5-minute SIP raw bars, regular hours, one request set per session
  python fetch.py quotes   quoted spread sample (10 fixed random days per trade-grid symbol, seed 22)
Bulk pulls refuse to start between 09:25 and 16:05 ET. Scratch only. Educational only - not financial advice."""
import glob, itertools, os, string, sys, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np, pandas as pd, lib
D = lib.D
RANKW = {"W": ("2023-07-03", "2023-12-29"), "S": ("2025-09-02", "2026-01-15")}


def no_market():
    assert not lib.market_hours(), "market hours: no bulk pulls between 09:25 and 16:05 ET"


# ---------------------------------------------------------------- rank
def assets():
    f = D + "/lists/assets.parquet"
    if os.path.exists(f): return pd.read_parquet(f)
    a = pd.DataFrame([x for st in ("active", "inactive") for x in lib.get(lib.REF + "assets", dict(status=st, asset_class="us_equity"))])[["symbol", "name", "exchange", "status"]]
    a = a[a.symbol.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")].sort_values("status").drop_duplicates("symbol"); a.to_parquet(f); return a


def dead_job(a):
    s, (w0, w1) = a; out = {}
    for k, v in lib.pages("bars", s, w0, w1, timeframe="1Month", adjustment="raw").items():
        if max(x["c"] * x["v"] for x in v) >= 3e8: out[k] = 1        # >= $300M traded in some month of the window
    return list(out)


def daily_job(a):
    syms, w0, w1, adj = a
    return [(k, x["t"][:10], x["o"], x["h"], x["l"], x["c"], x["v"]) for k, v in lib.pages("bars", syms, w0, w1, timeframe="1Day", adjustment=adj).items() for x in v]


def rank():
    no_market(); a = assets(); known = set(a.symbol)
    T = ["".join(p) for n in (1, 2, 3, 4) for p in itertools.product(string.ascii_uppercase, repeat=n)]; T = [t for t in T if t not in known]
    for tag, w in RANKW.items():
        f = f"{D}/lists/rank_{tag}.parquet"
        if os.path.exists(f): continue
        B = [T[i:i + 1000] for i in range(0, len(T), 1000)]
        with ThreadPoolExecutor(12) as ex: dead = sorted({s for r in ex.map(dead_job, [(b, w) for b in B]) for s in r})
        sy = sorted(known | set(dead)); J = [(sy[i:i + 100], w[0], w[1], "raw") for i in range(0, len(sy), 100)]
        with ThreadPoolExecutor(12) as ex: r = [y for x in ex.map(daily_job, J) for y in x]
        d = pd.DataFrame(r, columns=["sym", "day", "o", "h", "l", "c", "v"]); lib.guard_dates(d.day); d["dead"] = d.sym.isin(dead); d.to_parquet(f)
        print(tag, w, len(d), "rows", d.sym.nunique(), "symbols", len(dead), "tickers missing from the asset list", flush=True)


# ---------------------------------------------------------------- study symbols
def study():
    """{symbol: first date of 5-minute bars}. Daily bars start earlier for the ATR / beta warm-up."""
    s = {x: "2016-04-01" for x in lib.INDEX + lib.SECTOR}
    for x in lib.CBLOCK: s[x] = "2021-01-04"
    c = pd.read_csv(lib.RES + "/controls_S.csv"); c = c[c.kept == 1]
    for x in lib.WAVE1 + lib.WAVE2 + list(c.symbol): s.setdefault(x, "2025-03-03")
    p = pd.read_csv(lib.RES + "/pairs_W.csv")
    for x in list(p.monthly) + list(p.weekly): s[x] = min(s.get(x, "9"), "2024-01-02")
    return s


def daily():
    no_market(); S = study(); out = []
    warm = {"2016-04-01": "2015-12-01", "2021-01-04": "2020-09-01", "2025-03-03": "2025-03-03", "2024-01-02": "2023-07-03"}
    for adj in ("raw", "split"):
        J = [([s], a, b, adj) for s, st in S.items() for a, b in lib.split_range(warm[st], lib.LAST)]
        with ThreadPoolExecutor(12) as ex: r = [y for x in ex.map(daily_job, J) for y in x]
        out.append(pd.DataFrame(r, columns=["sym", "day", "o", "h", "l", "c", "v"]))
    d = out[1].merge(out[0][["sym", "day", "c", "v"]].rename(columns=dict(c="rc", v="rv")), on=["sym", "day"]).sort_values(["sym", "day"])
    lib.guard_dates(d.day); d.to_parquet(D + "/daily/daily.parquet"); print(len(d), d.sym.nunique(), "symbols", d.day.min(), d.day.max(), "requests", lib.N[0])


# ---------------------------------------------------------------- 5-minute bars
F = "ohlcv"; NB = 78


def grid(day, sy):
    lib.guard(day); off = pd.Timestamp(day, tz="America/New_York"); z = off.tz_convert("UTC").hour * 60; r = []
    for i in range(0, len(sy), 60):
        x = lib.pages("bars", sy[i:i + 60], (off + pd.Timedelta(minutes=570)).isoformat(), (off + pd.Timedelta(minutes=959)).isoformat(), timeframe="5Min", adjustment="raw")
        for k, v in x.items():
            o = np.full((len(F), NB), np.nan, np.float32)
            for b in v:
                j = (int(b["t"][11:13]) * 60 + int(b["t"][14:16]) - z - 570) // 5
                if 0 <= j < NB: o[:, j] = [b[f] for f in F]
            r.append((day, k, o))
    return r


def batch(b):
    with ThreadPoolExecutor(4) as ex: r = [y for x in ex.map(lambda a: grid(*a), b) for y in x]
    f = f"{D}/bars/{b[0][0]}.npz"; np.savez(f + ".tmp.npz", day=np.array([x[0] for x in r]), sym=np.array([x[1] for x in r]), x=np.stack([x[2] for x in r])); os.replace(f + ".tmp.npz", f); return len(r)


def bars():
    no_market(); S = study(); cal = sorted(pd.read_parquet(D + "/daily/daily.parquet", columns=["sym", "day"]).query("sym == 'SPY'").day)
    cal = [d for d in cal if "2016-04-01" <= d <= lib.LAST]; lib.guard_dates(cal)
    have = set(); [have.update(np.unique(np.load(f)["day"])) for f in glob.glob(D + "/bars/*.npz") if ".tmp" not in f]
    J = [(d, sorted(s for s, a in S.items() if a <= d)) for d in cal if d not in have]; B = [J[i:i + 16] for i in range(0, len(J), 16)]
    print(len(cal), "sessions", len(J), "to pull", sum(len(j[1]) for j in J), "symbol-sessions", flush=True); t0 = time.time(); n = 0
    with ProcessPoolExecutor(4) as ex:
        for i, q in enumerate(ex.map(batch, B)):
            n += q
            if i % 20 == 0: print(i, len(B), n, round(time.time() - t0), flush=True)
    print("done", n, round(time.time() - t0), flush=True)


# ---------------------------------------------------------------- quotes sample
def quote(x):
    s, d, c = x; t = pd.Timestamp(d, tz="America/New_York") + pd.Timedelta(minutes=c); lib.guard(d)
    try: q = lib.pages("quotes", [s], t.isoformat(), (t + pd.Timedelta(seconds=10)).isoformat(), cap=1).get(s) or []
    except Exception: return dict(sym=s, date=d, c=c, n=-1)
    q = pd.DataFrame(q)
    if q.empty: return dict(sym=s, date=d, c=c, n=0)
    q = q[(q.ap > q.bp) & (q.bp > 0)]
    if q.empty: return dict(sym=s, date=d, c=c, n=0)
    return dict(sym=s, date=d, c=c, n=len(q), spread=float((q.ap - q.bp).median()), mid=float(((q.ap + q.bp) / 2).median()))


def quotes():
    """10 fixed random full sessions per trade-grid symbol (seed 22) inside its own grid window; 13:05, 14:05, 15:55."""
    no_market(); cal = sorted(pd.read_parquet(D + "/daily/daily.parquet", columns=["sym", "day"]).query("sym == 'SPY'").day); cal = [d for d in cal if d not in lib.HALF]
    c = pd.read_csv(lib.RES + "/controls_S.csv"); c = c[c.kept == 1]; rng = np.random.default_rng(22); J = []
    win = {s: "2026-02-02" for s in lib.WAVE1 + lib.WAVE2 + list(c.symbol)}; win.update({"SPY": "2022-11-17", "QQQ": "2022-11-17", "IWM": "2024-04-25"})
    for s in sorted(win):
        ds = [d for d in cal if win[s] <= d <= lib.LAST]; lib.guard_dates(ds)
        J += [(s, str(d), m) for d in sorted(rng.choice(ds, 10, replace=False)) for m in (785, 845, 955)]
    with ThreadPoolExecutor(12) as ex: q = pd.DataFrame(ex.map(quote, J))
    q["half_bp"] = 1e4 * q.spread / q.mid / 2; q.to_csv(D + "/lists/quotes.csv", index=False); print(len(q), "samples", (q.n > 0).sum(), "with quotes", (q.n < 0).sum(), "failed")


if __name__ == "__main__": {"rank": rank, "daily": daily, "bars": bars, "quotes": quotes}[sys.argv[1]]()
