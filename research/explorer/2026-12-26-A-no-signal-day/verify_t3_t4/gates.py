"""Verifier T3 (own code): market columns from raw 1-minute bars and every gated setup's market condition, hand-written / read from the module's own CONDS. No T1/T3 code imported.
Educational only - not financial advice."""
import sys, os, re, ast, json, datetime as dt
from pathlib import Path
S = Path("/tmp/claude-0/-home-user-MCF/174d340f-130c-539a-ae85-9d0d2b0c49f2/scratchpad"); W = S / "v34"; M = Path("/home/user/MCF"); sys.path.insert(0, str(S))
import numpy as np, pandas as pd, pyarrow.parquet as pq
DAYS = [f"2026-12-{x}" for x in "02 03 04 07 08 09 10 11 14 15 16 17 18 21 22 23 24".split()]
def raw(d, syms=None, cols=("symbol", "ts", "open", "high", "low", "close", "volume")):
    p = S / f"packs_all/full-{d}.parquet"; p = p if p.exists() else S / f"packs_all/1min-{d}.parquet"
    x = pq.read_table(p, columns=list(cols), filters=[("symbol", "in", list(syms))] if syms else None).to_pandas(); t = pd.to_datetime(x.ts, utc=True).dt.tz_convert("America/New_York"); x["m"] = (t.dt.hour * 60 + t.dt.minute - 570).to_numpy(); x["symbol"] = x.symbol.astype(str)
    return x[(x.m >= 0) & (x.m < 390)].sort_values(["symbol", "m"], kind="stable")
def daily(d):
    x = pq.read_table(S / f"packs_all/1day-{d}.parquet").to_pandas(); t = pd.to_datetime(x.ts, utc=True).dt.tz_convert("America/New_York"); x["day"] = t.dt.date.astype(str); x["symbol"] = x.symbol.astype(str); return x[x.day < d].sort_values(["symbol", "day"])
def uni(a, d): return set(pd.read_csv(S / f"uni/{a}_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol)
def earn(a, d): p = S / f"live/{a}/earnings/{d}.json"; return set(json.load(open(p))["symbols"]) if p.exists() else set()
def snap(a, d): return json.load(open(S / f"live/{a}/setups/{d}.json"))
def market(d, accts):
    """{account: table indexed by the 5-minute bar's close HHMM}."""
    f = W / f"mkt-{d}.pkl"
    if f.exists(): return pd.read_pickle(f)
    x = raw(d); x["b"] = x.m // 5; g = x.groupby(["symbol", "b"], sort=True); b = g.agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum")).reset_index()
    tp = (b.h + b.l + b.c) / 3 * b.v; vw = tp.groupby(b.symbol).cumsum() / b.v.groupby(b.symbol).cumsum(); b["up_vw"] = np.where(vw.notna(), b.c > vw, np.nan).astype(float); b["vd"] = (b.c / vw - 1) * 100; op = b.groupby("symbol").o.transform("first"); b["fo"] = (b.c / op - 1) * 100; b["up_op"] = (b.c > op).astype(float)
    # (vd > 0) in the live code is (c - vw)/vw*100 > 0, the same sign as c > vw
    dy = daily(d); n = dy.groupby("symbol").size(); n = set(n.index[n >= 15]); q = dy.groupby("symbol").tail(30); dv = (q.close * q.volume).groupby(q.symbol).apply(lambda s: s.tail(20).mean()); c2 = q.groupby("symbol").close.apply(lambda s: s.iloc[-1] / s.iloc[-2] - 1 if len(s) > 1 else np.nan); out = {}
    for a in accts:
        P = (uni(a, d) & n) - earn(a, d); z = b[b.symbol.isin(P | {"SPY", "QQQ"})].groupby("b")[["up_vw", "up_op"]].mean(); z.columns = ["breadth", "breadth_open"]
        s = b[b.symbol == "SPY"].set_index("b"); r = b[b.symbol == "QQQ"].set_index("b"); z["spy_fo"], z["qqq_fo"], z["qqq_vwap"] = s.fo, r.fo, r.vd; k = [i for i in P if dv.get(i, 0) >= 95e6]; z["disp_prev"] = float(c2.reindex(k).dropna().clip(-.5, .5).std() * 100)
        m = (z.index.to_numpy() + 1) * 5 + 570; z.index = m // 60 * 100 + m % 60; z = z[z.index <= (1250 if d.endswith("24") else 1505)]; out[a] = z
    pd.to_pickle(out, f); return out
OPS = {"<=": np.less_equal, "<": np.less, ">=": np.greater_equal, ">": np.greater, "==": np.equal}; CTX = {"spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap", "disp_prev"}
_src = {}
def src(mod):
    if mod not in _src:
        t = ast.parse(open(M / mod).read()); c = {}
        for n in t.body:
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
                try: c[n.targets[0].id] = ast.literal_eval(n.value)
                except Exception: pass
        _src[mod] = (c, open(M / mod).read())
    return _src[mod]
def win(block, mod):
    c, _ = src(mod); lo, hi = block.get("window") or (950, 1500); lo, hi = max(950, lo), min(1500, hi); w = c.get("WINDOW")
    b = Path(mod).name
    if b == "H5V.py": w = None
    H = {"RWN3-": (950, 1030), "RWN4-": (950, 1130), "NM-RWN5-": (1005, 1130), "RWN5-": (950, 1130), "RWR3-": (950, 1030), "RWR4-": (950, 1100), "MF3-open-": (950, 1055)}
    for k, v in H.items():
        if b.startswith(k): w = v
    return (max(lo, w[0]), min(hi, w[1])) if w else (lo, hi)
def gate(setup, mod, t, d):
    """None = no market condition; else (bool per bar of t, text)."""
    b = Path(mod).name; c, s = src(mod); T = t.index.to_numpy(); v = lambda k: t[k].to_numpy(float); F = lambda x: np.asarray(x, bool)
    def sh(x, k): return np.r_[np.full(k, np.nan), x[:-k]]
    def at950(x): i = np.flatnonzero(T == 950); return x[i[0]] if len(i) else np.nan
    since = ((1 + v("spy_fo") / 100) / (1 + at950(v("spy_fo")) / 100) - 1) * 100
    def back(n):       # SPY change over n minutes, reference bar never before 09:50
        x = np.where(T >= 950, v("spy_fo"), np.nan); return ((1 + v("spy_fo") / 100) / (1 + sh(x, n // 5) / 100) - 1) * 100
    fell = F((v("spy_fo") <= -.3) & (v("spy_fo") >= -.75) & (back(30) < 0)); dow = pd.Timestamp(d).dayofweek
    if "CONDS" in c:
        m = np.ones(len(T), bool); tx = []
        for a, o, x in c["CONDS"]:
            if a in CTX: m &= OPS[o](v(a), float(x)); tx.append(f"{a} {o} {x}")
        if "def br_chg" in s: x = v("breadth"); m &= x - at950(x) <= .2; tx.append("breadth change since 09:50 <= .2")
        return (m, " & ".join(tx)) if tx else None
    if b.startswith("CWT14-failbrk-orl-p10-long-WB5"): return since >= -.2, "since950"
    if b.startswith("ETFDISP"): return v("disp_prev") >= 2.6438, "disp"
    if b.startswith(("LD1-", "LD4-", "LD5-")): return v("breadth") >= sh(v("breadth"), 2) + .05, "breadth rise"
    if b.startswith(("LD3-", "LD7-")): q = np.fmin.accumulate(v("spy_fo")); return (q <= -.15) & (v("spy_fo") >= q + .1), "spy dip turn"
    if b.startswith(("LD2-", "LD6-", "LD8-")):
        x = v("qqq_fo" if b[2] == "2" else "spy_fo"); br = np.where(T >= 950, v("breadth"), np.nan); m = (br >= np.fmin.accumulate(br) + .1) & (x > sh(x, 1))
        if b[2] != "6": m &= np.fmin.accumulate(x) <= (-.15 if b[2] == "2" else -.3)
        return m, "dip turn"
    if b.startswith("NM-MF3-qqqdn"): return v("qqq_fo") < 0, "qqq_fo < 0"
    if b.startswith("MF3-open-flowsell-rsi5hi-WB2"): return v("spy_fo") <= 0, "spy_fo <= 0"
    if b.startswith("RWN3"): return v("spy_fo") > 0, "spy_fo > 0"
    if b.startswith("RWN4"): return (v("spy_fo") > .5) & (dow != 4), "spy>.5 notfri"
    if b.startswith(("RWN5", "NM-RWN5")): return np.full(len(T), dow == 0), "Monday"
    if b.startswith(("RWR3", "RWR4")): return v("qqq_fo") > 0, "qqq_fo > 0"
    if b.startswith(("RW1-gapdn-bounce-flowsell-short-FD-WB3", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4")): return since <= .2, "since950 <= .2"
    if b.startswith("RW3-gapdn-rsi5pop-flowsell-short-FD-WB4"): return ~(F(since > .15) & (T > 1200)), "RW3"
    if b.startswith("RW7-gapdn-bounce-early-short-FD-WB3"):
        r = pd.Series(v("spy_fo"), index=T); mi = T // 100 * 60 + T % 100; q = np.maximum(mi - 30, 590); ref = r.reindex(q // 60 * 100 + q % 60).to_numpy(); return (since <= .1) & (((1 + v("spy_fo") / 100) / (1 + ref / 100) - 1) * 100 <= .2), "RW7"
    if b.startswith("ST7-rsi50dn-long-pm-t1s1-FD-WB1"): return since <= .1, "since950 <= .1"
    if b.startswith("ST7Q"): return v("qqq_vwap") <= 0, "qqq_vwap"
    if b.startswith("ULT-05"): sg = -1 if setup.lower().endswith(("-s", "_s", "-short", "_short")) else 1; return sg * since >= -.15, "ULT05"
    if b.startswith("ULT-07"): return back(60) > -.4, "ULT07"
    if b.startswith("ULT-09"): return since <= -.2, "ULT09"
    if b.startswith(("ULT-13", "ULT-22")): return ~fell & np.isfinite(v("spy_fo")), "univ_ok"
    if b.startswith("ULT-14"): return (since <= .2) if setup.lower().endswith(("-s", "_s", "-short", "_short")) else (back(60) > -.4), "ULT14"
    if b.startswith("H5V"): return (~fell if setup[-2:] in ("-F", "-K", "-V", "-Q") else np.ones(len(T), bool)) & np.isfinite(v("spy_fo")), "H5V"
    if b.startswith(("pod-thrasher-intraday-breadth-thrust", "pod-breadth-thrust-midday")):
        k = T >= 950; br, f, q = v("breadth")[k], v("spy_fo")[k], v("qqq_vwap")[k]; TT = T[k]; m = np.zeros(len(T), bool); st = "thrasher" in b; n = 9 if st else 6
        for i in range(1, len(br)):
            lo = np.nanmin(br[max(0, i - n):i]); ok = lo <= .3 and br[i] >= (.7 if st else .6) and (f[i] - np.nanmin(f[max(0, i - (9 if st else 99)):i + (1 if st else 0)]) >= (.5 if st else .3)) and (st or q[i] > 0); m[np.flatnonzero(k)[i]] = ok
        return m, "thrust"
    if re.search(r"spy_fo|qqq_fo|breadth|disp_prev|dayofweek", s): return "CHECK", b
    return None
if __name__ == "__main__":
    from pop import d as P
    L = P[P.type == "lab"]; ac = sorted(P.account.unique())
    for d in DAYS: market(d, ac); print(d, flush=True)
