"""Build events (signal + random control) and fetch the option contracts each structure would have used.
Read-only Alpaca market-data GET. Educational only - not financial advice.
Usage (repo root): python research/options_1201/options/fetch_opts.py <scratch_dir>
Rules frozen in PREREG.md. Writes <scratch>/events.parquet and <scratch>/legs.parquet (one row per event x DTE x
target delta, with the entry and the 15-min path of the chosen contract)."""
import datetime as dt
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

sys.path.insert(0, "research/options_1201/data")
import optdata as od  # noqa: E402

U = ["SPY", "QQQ", "IWM", "NVDA", "TSLA", "AAPL", "MSFT", "AMZN", "META", "GOOGL", "AMD"]
ETF = {"SPY", "QQQ", "IWM"}
NY = "America/New_York"
REAL0, LAST_ENTRY = "2024-01-18", "2026-11-20"
LOCK = ("2024-11-01", "2025-02-28")
HZ = {"H2": dict(hold=2, dtes=(7, 14)), "H5": dict(hold=5, dtes=(21, 40))}
TARGETS = (0.70, 0.65, 0.50, 0.30)


def split(d):
    if "2023-01-01" <= d <= "2024-09-30":
        return "T2"
    if ("2024-10-01" <= d <= "2024-10-31") or ("2025-03-01" <= d <= "2025-09-30"):
        return "FIT"
    if "2025-10-01" <= d <= "2026-11-27":
        return "CHECK"
    return "none"


def load(scr):
    u15 = pd.read_parquet(f"{scr}/u15.parquet")
    u15["date"] = u15.t.dt.strftime("%Y-%m-%d")
    ud = pd.read_parquet(f"{scr}/ud.parquet")
    cal = sorted(ud[ud.symbol == "SPY"].date)
    return u15, ud, cal


def make_events(cal):
    t12 = pd.read_csv("research/options_1201/edge_12day/trades.csv.gz")
    s12 = t12[(t12.cfg == "C1_E1") & t12.symbol.isin(U)][["symbol", "date"]].assign(hz="H2")
    c6 = set(map(tuple, t12[(t12.cfg == "C6_E1")][["symbol", "date"]].values))
    e37 = pd.read_csv("research/options_1201/edge_37day/out/events.csv.gz")
    s37 = e37[e37.C3 & e37.symbol.isin(U)][["symbol", "date"]].assign(hz="H5")
    sig = pd.concat([s12, s37]).assign(kind="sig")
    sig["c6"] = [(s, d) in c6 for s, d in zip(sig.symbol, sig.date)]
    pos = {d: i for i, d in enumerate(cal)}

    def ok(sym, d, hold):
        if d not in pos or pos[d] + hold >= len(cal):
            return False
        ex = cal[pos[d] + hold]
        if not (d >= "2023-01-03" and d <= LAST_ENTRY):
            return False
        if not (ex < LOCK[0] or d > LOCK[1]):
            return False
        if sym == "NVDA" and d <= "2024-06-07" and ex >= "2024-06-10":
            return False
        return split(d) != "none"
    sig = sig[[ok(s, d, HZ[h]["hold"]) for s, d, h in zip(sig.symbol, sig.date, sig.hz)]]
    rng = np.random.default_rng(1201)
    ctl = []
    for (sym, hz), g in sig.groupby(["symbol", "hz"]):
        hold = HZ[hz]["hold"]
        for sp, gg in g.groupby(g.date.map(split)):
            for era_real, ggg in gg.groupby(gg.date >= REAL0):
                pool = [d for d in cal if split(d) == sp and (d >= REAL0) == era_real and ok(sym, d, hold)]
                for d in rng.choice(pool, size=2 * len(ggg), replace=True):
                    ctl.append(dict(symbol=sym, date=d, hz=hz, kind="ctl", c6=False))
    ev = pd.concat([sig, pd.DataFrame(ctl)], ignore_index=True)
    ev["split"] = ev.date.map(split)
    ev["exit"] = [cal[pos[d] + HZ[h]["hold"]] for d, h in zip(ev.date, ev.hz)]
    ev["real"] = ev.date >= REAL0
    ev["eid"] = np.arange(len(ev))
    return ev


def expiry(entry, exit_, dte, calset):
    tgt = dt.date.fromisoformat(entry) + dt.timedelta(days=dte)
    fri = [tgt + dt.timedelta(days=k) for k in range(-6, 7) if (tgt + dt.timedelta(days=k)).weekday() == 4]
    fri = sorted(fri, key=lambda f: (abs((f - tgt).days), f))
    for f in fri + [fri[0] + dt.timedelta(days=7 * k) for k in range(1, 4)]:
        e = f if f.isoformat() in calset or f.isoformat() > max(calset) else f - dt.timedelta(days=1)
        if e.isoformat() > exit_:
            return e
    raise ValueError


def strikes(sym, spot, dte):
    lo, hi = (0.90, 1.12) if dte <= 14 else (0.88, 1.15)
    base = 1.0 if (sym in ETF or spot < 150) else 2.5 if spot < 700 else 5.0
    if spot < 25:
        base = 0.5
    k = np.arange(math.floor(spot * lo / base) * base, spot * hi + base, base)
    return [round(x, 2) for x in k]


def T_years(ts, exp):
    close = pd.Timestamp(f"{exp} 16:00", tz=NY)
    return max((close - ts).total_seconds(), 60) / (365.0 * 86400)


def ts_ny(d, hm):
    return pd.Timestamp(f"{d} {hm}", tz=NY)


def bars15(symbols, start, end):
    out = {}
    for i in range(0, len(symbols), 100):
        out.update(od.option_bars(symbols[i:i + 100], start.isoformat(), end.isoformat(), timeframe="15Min"))
    return {s: v.tz_convert(NY) if v.index.tz is not None else v for s, v in out.items()}


def process(ev, u15g, calset):
    sym, d, ex = ev.symbol, ev.date, ev.exit
    ub = u15g.get((sym, d))
    if ub is None or ub.index.max().strftime("%H:%M") != "15:45":
        return [dict(eid=ev.eid, err="no_under_entry")]
    t_in = ub.index.max()
    s_in = float(ub.vwap.iloc[-1])
    rows = []
    for dte in HZ[ev.hz]["dtes"]:
        exp = expiry(d, ex, dte, calset)
        syms = [od.occ_symbol(sym, exp, True, k) for k in strikes(sym, s_in, dte)]
        od.assert_not_locked(d, d)
        b = bars15(syms, ts_ny(d, "09:30"), ts_ny(d, "16:00"))
        cand = []
        for s, df in b.items():
            df = df[df.index <= t_in]
            if df.empty:
                continue
            last = df.iloc[-1]
            K = od.parse_occ(s)["strike"]
            u_at = ub.vwap.get(df.index[-1], np.nan)
            iv = od.implied_vol(float(last.vwap), float(u_at), K, T_years(df.index[-1], exp)) if u_at == u_at else np.nan
            if not (iv == iv) or iv <= 0.02:
                continue
            fb = df.index[-1] != t_in
            px = float(last.vwap) if not fb else od.bs_price(s_in, K, T_years(t_in, exp), iv)
            delta = od.bs_delta(s_in, K, T_years(t_in, exp), iv)
            cand.append(dict(sym=s, K=K, iv=iv, px=px, delta=delta, fb_in=fb, vol=float(df.volume.sum())))
        if not cand:
            rows.append(dict(eid=ev.eid, dte=dte, err="no_contracts"))
            continue
        cdf = pd.DataFrame(cand)
        chosen = {}
        for tg in TARGETS:
            r = cdf.iloc[(cdf.delta - tg).abs().argmin()]
            chosen[tg] = r
        cs = sorted({r.sym for r in chosen.values()})
        od.assert_not_locked(d, ex)
        path = bars15(cs, ts_ny(d, "15:45"), ts_ny(ex, "16:00"))
        for tg, r in chosen.items():
            p = path.get(r.sym)
            pv = {} if p is None else {k.isoformat(): float(v) for k, v in p.vwap.items()}
            rows.append(dict(eid=ev.eid, dte=dte, expiry=exp.isoformat(), target=tg, sym=r.sym, K=r.K, iv_in=r.iv,
                             px_in=r.px, delta_in=r.delta, fb_in=bool(r.fb_in), vol_in=r.vol, s_in=s_in,
                             t_in=t_in.isoformat(), path=json.dumps(pv), err=""))
    return rows


def main(scr):
    u15, ud, cal = load(scr)
    calset = set(cal)
    ev = make_events(cal)
    ev.to_parquet(f"{scr}/events.parquet")
    print(ev.groupby(["hz", "kind", "real", "split"]).size())
    u15i = u15.set_index("t")
    u15g = {k: g for k, g in u15i.groupby(["symbol", "date"])}
    todo = ev[ev.real]
    res = []
    with ThreadPoolExecutor(8) as ex:
        for i, rows in enumerate(ex.map(lambda e: _safe(e, u15g, calset), [r for r in todo.itertuples()])):
            res += rows
            if i % 200 == 0:
                print(i, len(todo), flush=True)
    pd.DataFrame(res).to_parquet(f"{scr}/legs.parquet")


def _safe(e, u15g, calset):
    try:
        return process(e, u15g, calset)
    except Exception as x:  # noqa: BLE001
        return [dict(eid=e.eid, err=f"exc:{type(x).__name__}:{x}"[:200])]


if __name__ == "__main__":
    main(sys.argv[1])
