"""A9 T2: the yardstick R of every opportunity (label: Yardstick, an offline estimate, never Live).

python yard.py taken    TAKEN rows only -> scratch/taken.csv.gz (calibration input)
python yard.py blocked  needs calib.json with the sha256 of this file (code frozen on taken rows) -> yard.csv.gz, yard_first.csv.gz
Entry, exits, costs: PREREG "Yardstick R" + AMENDMENTS 5-9. No gate-level figure is printed. Educational only - not financial advice."""
import glob
import gzip
import hashlib
import json
import math
import os
import sys
from datetime import time

import numpy as np
import pandas as pd
import yaml

from mcf.backtest.engine import Costs, lot_shares, simulate, slot_notional
from mcf.config import load_config
from mcf.costs import pnl_adj
from mcf.strategies.base import Signal

S = "/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad"
OUT = os.path.dirname(os.path.abspath(__file__))
NY = "America/New_York"
HALF = "2026-12-24"
ZERO = Costs(0.0, 0.0, 0.0)
WHY = {"stop": "stop", "trail": "stop", "breakeven": "stop", "target": "target", "timestop": "timestop",
       "spy_exit": "spy_exit", "time": "flatten", "eod": "flatten"}
MAX_WAIT_S = 120


def sizing():
    base = yaml.safe_load(open("/home/user/MCF/config/default.yaml"))["account"]
    out = {}
    for f in glob.glob("/home/user/MCF/config/account_*.yaml"):
        out[os.path.basename(f)[8:-5]] = {**base, **(yaml.safe_load(open(f)).get("account") or {})}
    return out


def load_quotes():
    """Every recorded two-sided quote of the ten accounts' run-1 decisions (price data only)."""
    rows = []
    for f in glob.glob(f"{S}/tree/*/quotes/2026-12-*/*.jsonl.gz"):
        a = f.split("/")[-4]
        with gzip.open(f, "rt") as h:
            for ln in h:
                q = json.loads(ln)
                b, k = q.get("bid"), q.get("ask")
                if b and k and b > 0 and k >= b:
                    rows.append((f.split("/")[-2], q["sym"], q["t"], a, q["strat"], int(q["side"]), float(b), float(k)))
    q = pd.DataFrame(rows, columns=["date", "symbol", "ts", "account", "setup", "side", "bid", "ask"])
    q["t"] = (pd.to_datetime(q.ts, utc=True, format="ISO8601") - pd.Timestamp(0, tz="UTC")).dt.total_seconds()
    assert q.t.between(1.79e9, 1.80e9).all()                       # epoch seconds
    q["bps"] = (q.ask - q.bid) / ((q.ask + q.bid) / 2) * 1e4
    return q.sort_values(["date", "symbol", "t"], kind="stable")


class Spreads:
    """AMENDMENTS 9: own quote; same symbol within 30 min (latest at or before the moment, else earliest after);
    same symbol that day (same order); median of names in the same price x 09:30-09:49 dollar-volume bucket that day."""

    def __init__(self, q, dv, px):
        self.by = {k: (g.t.to_numpy(), g.bps.to_numpy(), g.key.to_numpy()) for k, g in q.groupby("symbol")}
        self.dv, self.edges = dv, np.array([5, 10, 20, 50, 100, 200])
        self.dq = np.nanquantile(dv.to_numpy(), [.2, .4, .6, .8]) if len(dv) else np.array([])
        m = q.groupby("symbol").bps.median()
        self.names = pd.DataFrame({"bps": m, "p": np.searchsorted(self.edges, px.reindex(m.index).to_numpy()),
                                   "v": np.searchsorted(self.dq, dv.reindex(m.index).fillna(0).to_numpy())})
        self.cell = self.names.groupby(["p", "v"]).bps.agg(["median", "size"])
        self.bypx = self.names.groupby("p").bps.agg(["median", "size"])

    def get(self, sym, t, price, skip=None):
        x = self.by.get(sym)
        if x is not None:
            tt, bps, key = x
            keep = np.ones(len(tt), bool) if skip is None else key != skip
            tt, bps = tt[keep], bps[keep]
            if len(tt):
                i = np.searchsorted(tt, t + 1e-6, side="right")
                if i > 0 and t - tt[i - 1] <= 1800:
                    return bps[i - 1], "30min_before"
                if i < len(tt) and tt[i] - t <= 1800:
                    return bps[i], "30min_after"
                return (bps[i - 1], "day_before") if i > 0 else (bps[i], "day_after")
        p = int(np.searchsorted(self.edges, price))
        v = int(np.searchsorted(self.dq, self.dv.get(sym, 0.0)))
        if (p, v) in self.cell.index and self.cell.loc[(p, v), "size"] >= 5:
            return float(self.cell.loc[(p, v), "median"]), "bucket"
        if p in self.bypx.index and self.bypx.loc[p, "size"] >= 5:
            return float(self.bypx.loc[p, "median"]), "bucket_price"
        return float(self.names.bps.median()), "day_median"


def day_bars(day, syms):
    """symbol -> (minute-grid frame with missing minutes at the last close, volume 0; array of real-bar flags)."""
    b = pd.read_parquet(f"{S}/bars/1min-{day}.parquet")
    b["symbol"] = b.symbol.astype(str)
    b["ts"] = b.ts.dt.tz_convert(NY)
    t0 = pd.Timestamp(f"{day} 09:30", tz=NY)
    end = pd.Timestamp(f"{day} {'13:00' if day == HALF else '16:00'}", tz=NY)
    b = b[(b.ts >= t0) & (b.ts < end)]
    m20 = b[b.ts < t0 + pd.Timedelta(minutes=20)]
    dv = (m20.close * m20.volume).groupby(m20.symbol).sum()
    px = m20.groupby("symbol").close.last()
    grid = pd.date_range(t0, end, freq="1min", inclusive="left")
    out = {}
    for s, g in b[b.symbol.isin(syms)].groupby("symbol"):
        g = g.set_index("ts")[["open", "high", "low", "close", "volume"]]
        assert g.index.is_unique
        f = g.reindex(grid)
        real = f.close.notna().to_numpy()
        c = f.close.ffill()
        for k in ("open", "high", "low"):
            f[k] = f[k].where(real, c)
        f["close"], f["volume"] = c, f.volume.fillna(0)
        out[s] = (f, real)
    return out, dv, px, t0


def one(r, m, bars, t0, spread, cfg, acct):
    """r: side, symbol, setup, date, ts, ref, stop, target. spread = (value, unit $ or bps, source)."""
    out = {"status": "ok", "r_yard": np.nan, "r_gross": np.nan, "spread_bps_used": np.nan, "spread_src": spread[2],
           "entry_time_y": None, "entry_y": np.nan, "exit_time_y": None, "exit_y": np.nan, "exit_reason_y": None,
           "exit_engine": None, "shares_y": np.nan}
    side, ref, stop = int(r.side), float(r.ref), float(r.stop)
    target = None if pd.isna(r.target) else float(r.target)
    if side * (ref - stop) <= 0:
        return {**out, "status": "bad_stop"}
    if r.symbol not in bars:
        return {**out, "status": "no_bars"}
    f, real = bars[r.symbol]
    ts = pd.Timestamp(r.ts).tz_convert(NY)
    e0 = math.ceil((ts - t0).total_seconds() / 60)
    nxt = np.flatnonzero(real[max(e0, 0):])
    if not len(nxt):
        return {**out, "status": "no_bar_120s"}
    e = max(e0, 0) + int(nxt[0])
    if (f.index[e] - ts).total_seconds() > MAX_WAIT_S:
        return {**out, "status": "no_bar_120s"}
    flat = time(12, 55) if r.date == HALF else time(15, 55)
    raw = float(f.open.iloc[e])
    out.update(entry_time_y=f.index[e], entry_y=raw)
    if f.index[e].time() >= flat:
        return {**out, "status": "after_flatten"}
    if side * (raw - stop) <= 0:
        return {**out, "status": "stop_passed"}
    if target is not None and side * (target - raw) <= 0:
        return {**out, "status": "target_passed"}
    mg = {k: (None if pd.isna(v) else v) for k, v in m.items()}
    ts_min, ts_r = mg["time_stop_min"], mg["time_stop_min_r"]
    if r.setup == "BEG-GNG-gap-and-go-long":       # its 12:00 clock exit, set per signal in the module
        ts_min, ts_r = max(1, int((t0 + pd.Timedelta(minutes=150) - f.index[e]).total_seconds() // 60)), 99.0
    b = f.iloc[e - 1:]
    if not real[:e].any():                           # no earlier print: the row before the entry is never read
        b = b.fillna(raw)
    sig = Signal(r.symbol, r.setup, side, 0, stop, target, "market", exit_by=None, scale_out_r=None,
                 be_at_r=mg["be_at_r"], trail_r=mg["trail_r"], trail_after_r=mg["trail_after_r"] or 1.0,
                 time_stop_min=None if ts_min is None else int(ts_min), time_stop_min_r=ts_r or 0.0,
                 spy_exit_pct=mg["spy_exit_pct"], spy_exit_only_losing=bool(mg["spy_exit_only_losing"]))
    tr = simulate(sig, b, flat, ZERO, spy=bars["SPY"][0] if sig.spy_exit_pct else None)
    assert tr is not None and abs(tr.entry - raw) < 1e-9
    why = WHY[tr.exit_reason]
    val, unit, _ = spread
    half = val / 2 if unit == "$" else val / 1e4 * raw / 2
    q = max(1, lot_shares(acct, float(acct["starting_equity"]), acct["starting_equity"] * acct["risk_per_trade_pct"] / 100,
                          abs(ref - stop), ref, slot_notional(acct)))
    en = raw + side * half
    ex = tr.exit - (0.0 if why == "target" else side * half)
    adj, tag = pnl_adj(side * (ex - en) * q, side, en, q, [(q, ex, why)], target, r.date, cfg)
    assert tag == "lr8"
    risk = abs(ref - stop)
    return {**out, "r_yard": adj / (risk * q), "r_gross": side * (tr.exit - raw) / risk, "spread_bps_used": 2 * half / raw * 1e4,
            "exit_time_y": tr.exit_time, "exit_y": tr.exit, "exit_reason_y": why, "exit_engine": tr.exit_reason, "shares_y": q}


def score(o, diag=False):
    """o: opp_id, account, date, setup, symbol, side, ts, ref, stop, target, bid, ask."""
    cfg, size = load_config(), sizing()
    mg = pd.read_csv(f"{OUT}/mgmt.csv.gz")
    K = list(mg.columns[mg.columns.get_loc("be_at_r"):])
    mgd = {(r["account"], r["date"], r["setup"]): {k: r[k] for k in K} for r in mg.to_dict("records")}
    q = load_quotes()
    q["key"] = q.account + "|" + q.ts + "|" + q.setup + "|" + q.symbol
    res = []
    for day, g in o.groupby("date"):
        bars, dv, px, t0 = day_bars(day, set(g.symbol) | {"SPY"})
        sp = Spreads(q[q.date == day], dv, px)
        for r in g.itertuples(index=False):
            t = pd.Timestamp(r.ts).timestamp()
            if pd.notna(r.bid) and r.bid > 0 and r.ask >= r.bid:
                s = (r.ask - r.bid, "$", "own")
            else:
                v, src = sp.get(r.symbol, t, r.ref)
                s = (v, "bps", src)
            x = one(r, mgd[(r.account, r.date, r.setup)], bars, t0, s, cfg, size[r.account])
            if diag:                                       # the fallback's guess for a row whose own quote is known
                x["imp_bps"], x["imp_src"] = sp.get(r.symbol, t, r.ref, skip=f"{r.account}|{r.ts}|{r.setup}|{r.symbol}")
            res.append({"opp_id": r.opp_id, **x})
    return pd.DataFrame(res)


def fmt(y):
    for c in ("r_yard", "r_gross"):
        y[c] = y[c].round(5)
    y["spread_bps_used"] = y.spread_bps_used.round(2)
    for c in ("entry_time_y", "exit_time_y"):
        y[c] = [None if x is None or pd.isna(x) else pd.Timestamp(x).strftime("%Y-%m-%dT%H:%M") for x in y[c]]
    return y


def main():
    mode = sys.argv[1]
    o = pd.read_csv(f"{OUT}/../build/opps.csv.gz", dtype={"bar_time": str})
    o = o[~o.r_partial_pack].rename(columns={"ts_et": "ts", "ref_price": "ref"})
    tk = o[o.gate == "TAKEN"]
    cols = ["opp_id", "account", "date", "setup", "symbol", "side", "ts", "ref", "stop", "target", "bid", "ask"]
    sha = hashlib.sha256(open(__file__, "rb").read()).hexdigest()
    if mode == "taken":
        y = score(tk[cols], diag=True)
        y.to_csv(f"{S}/t2/taken.csv.gz", index=False)
        print(len(y), y.status.value_counts().to_dict(), "sha", sha[:12])
        return
    assert mode == "blocked"
    cal = json.load(open(f"{OUT}/calib.json"))
    assert cal["yard_py_sha256"] == sha, "yard.py changed after the freeze"
    gz = {"method": "gzip", "mtime": 0}
    yt = pd.read_csv(f"{S}/t2/taken.csv.gz").drop(columns=["imp_bps", "imp_src"])
    yb = fmt(score(o.loc[o.gate != "TAKEN", cols]))
    y = pd.concat([fmt(yt), yb]).set_index("opp_id").loc[o.opp_id].reset_index()
    assert y.opp_id.is_unique and len(y) == len(o)
    y.insert(1, "taken", (o.gate == "TAKEN").to_numpy())
    y.to_csv(f"{OUT}/yard.csv.gz", index=False, compression=gz)
    # AMENDMENTS 17: blocked-then-filled opportunities at their first blocked row
    d = tk[tk.delayed].drop(columns=["ts", "ref", "stop", "target", "bid", "ask"]).rename(
        columns={"first_ts_et": "ts", "first_ref_price": "ref", "first_stop": "stop", "first_target": "target"})
    q = load_quotes().drop_duplicates(["account", "ts", "setup", "symbol", "side"])[["account", "ts", "setup", "symbol", "side", "bid", "ask"]]
    d = d.merge(q, on=["account", "ts", "setup", "symbol", "side"], how="left")
    fmt(score(d[cols])).to_csv(f"{OUT}/yard_first.csv.gz", index=False, compression=gz)
    print("rows", len(y), "scored", int(y.r_yard.notna().sum()), y.groupby("taken").status.value_counts().to_dict(), "first", len(d))


if __name__ == "__main__":
    main()
