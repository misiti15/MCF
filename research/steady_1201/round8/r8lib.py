"""STEADY_1201 ROUND 8 shared library: liquidity provision on the short-term reversal signal.

Data (Alpaca market-data GET only, SIP feed; no orders, no secrets written):
  * 1-minute bars for the round-4 300-stock universe on each sampled session (multi-symbol bars GET), used only for the
    signal (features at the close of the decision bar) and the R unit.
  * NBBO quotes and trades around each candidate order (single-symbol GETs): the prevailing quote at a point in time
    is the newest quote with timestamp <= t (sort=desc, limit=1); trades are fetched over the entry window and the exit
    windows only. Nothing raw is written to disk.
  * Quote sizes: Alpaca reports SIP quote sizes in round lots (x100) before 2025-11-03 and in shares from 2025-11-03
    (probed on AAPL / MSFT / F, see out/size_units.txt). All queue arithmetic is in shares.

Signal (pre-registered simple reversal score, the same family as R7E, intraday bars only, no refit):
  per (session, decision bar i) over the eligible names (price >= $5, >= 20 of the last 30 bars traded, sigma30 > 0):
    clv1  close location of bar i, ((c-l)-(h-c))/(h-l)
    clv5  close location of bars i-4..i
    body5 (c_i - o_{i-4}) / (price * sigma30 * sqrt 5)
    rsi2  Wilder RSI(2) on 1-minute closes of the session up to bar i
    ret15 (c_i - c_{i-15}) / (price * sigma30 * sqrt 15)
  S = -mean(centred cross-sectional percentile ranks of the five). High S = just fell / closed weak -> long candidate.
  sigma30 = std of the last 30 one-minute log returns (bars <= i).

Execution simulation (per candidate, both sides simulated on the same data):
  T0 = close of bar i (minute boundary). The order is posted at Ta = T0 + LAT (2 s) at the NBBO bid (long) / ask (short)
  prevailing at Ta. Queue ahead = displayed NBBO size at that price at Ta (shares); our size q = ceil($10,000 / price).
  Fill rules (lit prints only, i.e. exchange != 'D' (TRF), regular-condition prints, timestamp strictly > Ta):
    N (normal):      a print strictly through our price (long: p < L), or cumulative lit volume printed AT our price
                     >= ahead + q.
    P (pessimistic): a lit print through our price by >= $0.01 only (no at-price queue credit at all).
    NL (latency):    rule N but prints in (Ta, Ta + 1 s] are ignored (lookahead / latency check).
  Cancel after C minutes (2 / 5 / 10): unfilled = no trade.
  Exit on the clock at Tx = T0 + H minutes (H = 5 / 15 / 30 / 60, or 15:55 'close'), never before the fill (C < H):
    M: market at Tx + LAT (sell the bid / buy the ask).
    P: post at the opposite quote at Tx + LAT with the same queue rule, timeout X = 2 min, then market at the quote
       prevailing at Tx + LAT + 2 min.
Costs (bps of price): the spread is paid / earned inside the simulation; LIVE-L non-spread components are charged in
full on every trade (round-6 r6lib.nonspread: 1 bp entry cushion + max(1 bp, $0.01) exit + SEC/TAF/CAT fees +
LIVE-L volatility-scaled slippage b x w + 1.2 bp borrow on shorts). NO exchange rebates are assumed: Alpaca retail
accounts do not receive maker rebates. Information-only view 'adj': the cushion / slippage items are dropped on the
legs that filled passively.
R unit w = max(10 bps, 2 x sigma30 x sqrt(H)) (round-6 convention), H = planned hold in minutes.
Locked block 2024-11-01..2025-02-28 never requested (asserted). Educational only - not financial advice."""
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
import orjson
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "round6"))
import r6lib as R6  # noqa: E402  (nonspread, dstats, strict, solid, deflated_sharpe; unchanged)

TZ = "America/New_York"
LOCK = ("2024-11-01", "2025-02-28")
DATA = Path(os.environ.get("R8DATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/r8data"))
SPLITS = {"FIT": [("2024-10-01", "2024-10-31"), ("2025-03-01", "2025-09-30")],
          "CHECK": [("2025-10-01", "2026-11-27")], "T2": [("2023-01-03", "2024-09-13")]}
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2025-07-03", "2025-11-28",
        "2025-12-24", "2026-11-27"}
SIZE_SWITCH = "2025-11-03"
LAT = 2_000_000_000
SEC = 1_000_000_000
MINUTE = 60 * SEC
T5 = (29, 59, 119, 209, 299)                 # bar index whose close is 10:00 10:30 11:30 13:00 14:30
F5 = tuple(range(29, 330, 5))                # every 5 minutes 10:00 .. 15:00
HOLDS_T5 = (5, 15, 30, 60, "close")
HOLDS_F5 = (5, 15, 30)
CANCELS = (2, 5, 10)
XOUT = 2                                     # passive exit timeout (minutes)
NOTIONAL = 10_000.0
FEATS = ("clv1", "clv5", "body5", "rsi2", "ret15")
BAD_TC = set("BCGHLMNOPQRTUVWZ4567 9".replace(" ", "")) | {"6"}
U = json.load(open(HERE.parent / "round4/out/universe.json"))["stocks"]

_H = None
_S = requests.Session()
_S.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=128, max_retries=3))
STATS = {"req": 0, "retry": 0}


def hdr():
    global _H
    if _H is None:
        _H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    return _H


def assert_open(day):
    assert not (LOCK[0] <= str(day) <= LOCK[1]), "locked block"


def get(url, params):
    for att in range(8):
        try:
            STATS["req"] += 1
            r = _S.get(url, headers=hdr(), params=params, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                STATS["retry"] += 1; time.sleep(1.5 + 2 * att); continue
            r.raise_for_status()
            return orjson.loads(r.content)
        except requests.RequestException:
            STATS["retry"] += 1; time.sleep(1.5 + 2 * att)
    raise RuntimeError(f"GET failed {url} {params}")


def iso(ns):
    return pd.Timestamp(int(ns), tz="UTC").strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def open_ns(day):
    return pd.Timestamp(f"{day} 09:30", tz=TZ).tz_convert("UTC").value


# ---------------------------------------------------------------------------------------------------------- calendar
def sessions(split):
    j = get("https://data.alpaca.markets/v2/stocks/SPY/bars", {"timeframe": "1Day", "start": "2023-01-01",
                                                              "end": "2026-11-28", "feed": "sip", "limit": 10000})
    d = sorted({b["t"][:10] for b in j["bars"]})
    out = []
    for a, b in SPLITS[split]:
        out += [x for x in d if a <= x <= b and x not in HALF and not (LOCK[0] <= x <= LOCK[1])]
    return out


# ------------------------------------------------------------------------------------------------------------ bars
def day_bars(day, syms=U):
    assert_open(day)
    o = open_ns(day)
    s, e = iso(o), iso(o + 390 * MINUTE)
    M = {k: np.full((len(syms), 390), np.nan) for k in "ohlcv"}
    ix = {x: i for i, x in enumerate(syms)}
    for k0 in range(0, len(syms), 100):
        chunk = syms[k0:k0 + 100]; tok = None
        while True:
            p = {"symbols": ",".join(chunk), "timeframe": "1Min", "start": s, "end": e, "feed": "sip",
                 "limit": 10000, "adjustment": "raw"}
            if tok:
                p["page_token"] = tok
            j = get("https://data.alpaca.markets/v2/stocks/bars", p)
            for sym, bl in (j.get("bars") or {}).items():
                r = ix[sym]
                t = np.array([b["t"][:19] for b in bl], dtype="datetime64[s]").astype("datetime64[ns]").astype(np.int64)
                m = ((t - o) // MINUTE).astype(int); ok = (m >= 0) & (m < 390)
                for k, f in zip("ohlcv", ("o", "h", "l", "c", "v")):
                    M[k][r, m[ok]] = np.array([b[f] for b in bl], float)[ok]
            tok = j.get("next_page_token")
            if not tok:
                break
    return M


def features(M):
    """-> dict of (nsym, 390) arrays: the five features, eligibility, price, sigma30 (bps), at each bar close."""
    c0 = M["c"]; miss = np.isnan(c0)
    c = pd.DataFrame(c0).T.ffill().T.to_numpy()
    o = np.where(miss, c, M["o"]); h = np.where(miss, c, M["h"]); lo = np.where(miss, c, M["l"])
    v = np.where(miss, 0.0, M["v"])
    n = c.shape[0]
    with np.errstate(divide="ignore", invalid="ignore"):
        lr = np.full_like(c, np.nan); lr[:, 1:] = np.log(c[:, 1:] / c[:, :-1])
        sig = pd.DataFrame(lr.T).rolling(30, min_periods=25).std().T.to_numpy()
        traded = pd.DataFrame((v > 0).T.astype(float)).rolling(30, min_periods=1).sum().T.to_numpy()
        clv1 = np.where(h > lo, ((c - lo) - (h - c)) / (h - lo), 0.0)
        H5 = pd.DataFrame(h.T).rolling(5, min_periods=5).max().T.to_numpy()
        L5 = pd.DataFrame(lo.T).rolling(5, min_periods=5).min().T.to_numpy()
        clv5 = np.where(H5 > L5, ((c - L5) - (H5 - c)) / (H5 - L5), 0.0)
        o4 = np.full_like(o, np.nan); o4[:, 4:] = o[:, :-4]
        body5 = (c - o4) / (c * sig * math.sqrt(5))
        c15 = np.full_like(c, np.nan); c15[:, 15:] = c[:, :-15]
        ret15 = (c - c15) / (c * sig * math.sqrt(15))
        d = np.zeros_like(c); d[:, 1:] = np.diff(c, axis=1); d = np.nan_to_num(d)
        up = np.zeros(n); dn = np.zeros(n); rsi2 = np.full_like(c, np.nan)
        for j in range(1, 390):
            up = up + (np.maximum(d[:, j], 0) - up) / 2; dn = dn + (np.maximum(-d[:, j], 0) - dn) / 2
            rsi2[:, j] = np.where(up + dn > 0, 100 * up / (up + dn), 50.0)
    elig = (c >= 5) & (traded >= 20) & (sig > 0) & np.isfinite(sig)
    return {"clv1": clv1, "clv5": clv5, "body5": body5, "rsi2": rsi2, "ret15": ret15, "elig": elig, "px": c,
            "sig_bps": sig * 1e4}


def score_at(F, i):
    """centred cross-sectional ranks of the five features at bar i over eligible names; S = -mean."""
    el = F["elig"][:, i].copy()
    for f in FEATS:
        el &= np.isfinite(F[f][:, i])
    S = np.full(len(el), np.nan)
    if el.sum() < 30:
        return S
    R = []
    for f in FEATS:
        x = pd.Series(F[f][el, i]).rank(pct=True).to_numpy() - 0.5
        R.append(x)
    S[el] = -np.mean(R, axis=0)
    return S


# ------------------------------------------------------------------------------------------------------------ ticks
def quote_at(sym, t_ns, lots):
    """prevailing NBBO at t (newest quote with timestamp <= t, crossed / zero quotes skipped). -> (bp, bs, ap, as) shares."""
    for back in (30, 600):
        j = get(f"https://data.alpaca.markets/v2/stocks/{sym}/quotes",
                {"start": iso(t_ns - back * SEC), "end": iso(t_ns), "limit": 50, "feed": "sip", "sort": "desc"})
        for q in j.get("quotes") or []:
            if q["bp"] > 0 and q["ap"] > 0 and q["ap"] > q["bp"]:
                m = 100 if lots else 1
                tq = np.datetime64(q["t"][:26].rstrip("Z"), "ns").astype(np.int64)
                assert tq <= t_ns
                return (q["bp"], q["bs"] * m, q["ap"], q["as"] * m)
    return (np.nan, np.nan, np.nan, np.nan)


def trades_in(sym, a_ns, b_ns):
    """lit, regular-condition prints with a < t <= b. -> (t ns, price, size)."""
    T, P, Z = [], [], []; tok = None
    while True:
        p = {"start": iso(a_ns), "end": iso(b_ns), "limit": 10000, "feed": "sip"}
        if tok:
            p["page_token"] = tok
        j = get(f"https://data.alpaca.markets/v2/stocks/{sym}/trades", p)
        for t in j.get("trades") or []:
            if t.get("x") == "D" or (set(t.get("c") or []) & BAD_TC) or t["s"] <= 0:
                continue
            T.append(t["t"][:26].rstrip("Z")); P.append(t["p"]); Z.append(t["s"])
        tok = j.get("next_page_token")
        if not tok:
            break
    t = np.array(T, dtype="datetime64[ns]").astype(np.int64) if T else np.zeros(0, np.int64)
    k = (t > a_ns) & (t <= b_ns)
    return t[k], np.array(P, float)[k], np.array(Z, float)[k]


def fill_time(tt, pp, ss, t_post, t_end, side, L, ahead, q, rule):
    """first fill time (ns) of a resting limit at L posted at t_post, or 0 if none by t_end.
    side +1 = resting bid (buy), -1 = resting offer (sell)."""
    k = (tt > t_post + (SEC if rule == "NL" else 0)) & (tt <= t_end)
    t, p, s = tt[k], pp[k], ss[k]
    if not len(t):
        return 0
    eps = 1e-9
    if rule == "P":
        thr = (p <= L - 0.01 + eps) if side > 0 else (p >= L + 0.01 - eps)
        w = np.flatnonzero(thr)
        return int(t[w[0]]) if len(w) else 0
    through = (p < L - eps) if side > 0 else (p > L + eps)
    at = np.abs(p - L) < eps
    cum = np.cumsum(np.where(at, s, 0.0))
    ok = through | (at & (cum >= ahead + q))
    w = np.flatnonzero(ok)
    return int(t[w[0]]) if len(w) else 0


RULES = ("N", "P", "NL")


def simulate(cand):
    """cand: dict(day, i, sym, set) -> flat dict of simulation primitives (both sides, all rules / holds)."""
    day, i, sym = cand["day"], int(cand["i"]), cand["sym"]
    assert_open(day)
    lots = day < SIZE_SWITCH
    o = open_ns(day)
    T0 = o + (i + 1) * MINUTE; Ta = T0 + LAT
    out = dict(cand)
    bp, bs, ap, as_ = quote_at(sym, Ta, lots)
    out.update(bp=bp, bs=bs, ap=ap, as_=as_)
    if not np.isfinite(bp):
        out["ok"] = False; return out
    out["ok"] = True
    q = math.ceil(NOTIONAL / ((bp + ap) / 2))
    out["q"] = q
    for C in CANCELS:
        b2, _, a2, _ = quote_at(sym, Ta + C * MINUTE, lots); out[f"mid_c{C}"] = (b2 + a2) / 2
    holds = HOLDS_T5 if cand["set"] == "T5" else HOLDS_F5
    close_t = o + 385 * MINUTE                                  # 15:55
    tx = {}
    for H in holds:
        x = close_t if H == "close" else min(T0 + H * MINUTE, close_t)
        tx[H] = x
    # trade windows: entry (Ta, Ta+10m] and each exit (Tx+LAT, Tx+LAT+2m]
    wins = [(Ta, Ta + 10 * MINUTE)] + [(x + LAT, x + LAT + XOUT * MINUTE) for x in tx.values()]
    wins.sort(); merged = []
    for a, b in wins:
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    parts = [trades_in(sym, a, b) for a, b in merged]
    tt = np.concatenate([p[0] for p in parts]); pp = np.concatenate([p[1] for p in parts]); ss = np.concatenate([p[2] for p in parts])
    srt = np.argsort(tt, kind="stable"); tt, pp, ss = tt[srt], pp[srt], ss[srt]
    for side, L, ahead in ((1, bp, bs), (-1, ap, as_)):
        sd = "L" if side > 0 else "S"
        for rule in RULES:
            f = fill_time(tt, pp, ss, Ta, Ta + 10 * MINUTE, side, L, ahead, q, rule)
            out[f"fill_{sd}_{rule}"] = (f - Ta) / SEC if f else -1.0
    for H, x in tx.items():
        xb, xbs, xa, xas = quote_at(sym, x + LAT, lots)
        fb, _, fa, _ = quote_at(sym, x + LAT + XOUT * MINUTE, lots)
        hk = str(H)
        out.update({f"xb_{hk}": xb, f"xa_{hk}": xa, f"fb_{hk}": fb, f"fa_{hk}": fa, f"tx_{hk}": (x - T0) / MINUTE})
        for side in (1, -1):
            sd = "L" if side > 0 else "S"
            # exit of a long = resting offer at the ask; exit of a short = resting bid at the bid
            L_, ah = (xa, xas) if side > 0 else (xb, xbs)
            for rule in RULES:
                if not np.isfinite(L_):
                    out[f"xp_{sd}_{rule}_{hk}"] = False; continue
                f = fill_time(tt, pp, ss, x + LAT, x + LAT + XOUT * MINUTE, -side, L_, ah, q, rule)
                out[f"xp_{sd}_{rule}_{hk}"] = bool(f)
    return out


# ------------------------------------------------------------------------------------------------------------ trades
def trades_from(sim, cfg, rule="N", sides=None):
    """Build the trade list for a config from the simulation table.
    cfg: set ('T5'/'F5'), K (per side per decision time), C (cancel min), H (hold), X ('P'/'M' exit).
    sides: None = the signal's side (top-K by S long, bottom-K short); 'flip' = the opposite side on the same names
    (used for the random-direction control via a per-row mask).
    One open position (or pending order) per symbol: a later candidate on a busy symbol is skipped and the next
    ranked one is taken. Returns a DataFrame with gross / spread / cost / net bps and R."""
    s = sim[(sim.set == cfg["set"]) & sim.ok.astype(bool) & (sim.kind != "rand")].copy()
    hk = str(cfg["H"]); C = cfg["C"]; K = cfg["K"]
    if f"xb_{hk}" not in s.columns:
        return pd.DataFrame()
    s = s[np.isfinite(s[f"xb_{hk}"])]
    s = s.sort_values(["day", "i", "side", "rank"])
    busy = {}
    keep = []
    dd, ii, sy, sd_, rk = s.day.to_numpy(), s.i.to_numpy(), s.sym.to_numpy(), s.side.to_numpy(), s["rank"].to_numpy()
    txm = s[f"tx_{hk}"].to_numpy()
    n_taken = {}
    for r in range(len(s)):
        key = (dd[r], ii[r], sd_[r])
        if n_taken.get(key, 0) >= K:
            continue
        start = ii[r] + 1
        if busy.get((dd[r], sy[r]), -1) > start:
            continue
        busy[(dd[r], sy[r])] = start + max(txm[r], C) + XOUT
        n_taken[key] = n_taken.get(key, 0) + 1
        keep.append(r)
    s = s.iloc[keep]
    return price_trades(s, cfg, rule, sides)


def price_trades(s, cfg, rule="N", sides=None):
    hk = str(cfg["H"]); C = cfg["C"]
    side = s.side.to_numpy() * (np.where(sides, -1, 1) if sides is not None else 1)
    sd = np.where(side > 0, "L", "S")
    fillt = np.where(side > 0, s[f"fill_L_{rule}"].to_numpy(), s[f"fill_S_{rule}"].to_numpy())
    filled = (fillt >= 0) & (fillt <= C * 60)
    bp, ap = s.bp.to_numpy(), s.ap.to_numpy(); mid0 = (bp + ap) / 2
    entry = np.where(side > 0, bp, ap)
    xb, xa, fb, fa = (s[f"{k}_{hk}"].to_numpy() for k in ("xb", "xa", "fb", "fa"))
    if cfg["X"] == "P":
        xp = np.where(side > 0, s[f"xp_L_{rule}_{hk}"].to_numpy(), s[f"xp_S_{rule}_{hk}"].to_numpy()).astype(bool)
        fbx = np.where(np.isfinite(fb), fb, xb); fax = np.where(np.isfinite(fa), fa, xa)
        ex = np.where(side > 0, np.where(xp, xa, fbx), np.where(xp, xb, fax))
    else:
        xp = np.zeros(len(s), bool)
        ex = np.where(side > 0, xb, xa)
    midx = (xb + xa) / 2
    gross = side * (ex - entry) / entry * 1e4                    # realised at the simulated prices
    mid_move = side * (midx - mid0) / mid0 * 1e4                 # mid-to-mid (signal) part
    Hm = s[f"tx_{hk}"].to_numpy()
    w = np.maximum(10.0, 2.0 * np.nan_to_num(s.sig_bps.to_numpy(), nan=5.0) * np.sqrt(Hm))
    px = mid0
    cost = R6.nonspread(px, w, side)
    cush = 1.0 + R6.bterm(px) * w / 2
    cost_adj = cost - cush - np.where(xp, np.maximum(1.0, 0.01 / px * 1e4) + R6.bterm(px) * w / 2 - 0.0, 0.0)
    mkt_gross = side * (np.where(side > 0, xb, xa) - np.where(side > 0, ap, bp)) / mid0 * 1e4
    T = pd.DataFrame({"date": s.day.to_numpy(), "i": s.i.to_numpy(), "sym": s.sym.to_numpy(), "side": side,
                      "daytype": s.daytype.to_numpy(), "filled": filled, "fill_s": fillt, "gross": gross,
                      "mid_move": mid_move, "spread": gross - mid_move, "cost": cost, "cost_adj": cost_adj,
                      "w": w, "xpass": xp, "mkt_gross": mkt_gross, "px": px,
                      "drift_c": side * (s[f"mid_c{min(C, 10)}"].to_numpy() - entry) / entry * 1e4,
                      "spr_bps": (ap - bp) / mid0 * 1e4})
    T["net"] = T.gross - T.cost; T["net_adj"] = T.gross - T.cost_adj
    T["R"] = T.net / T.w; T["R_adj"] = T.net_adj / T.w
    return T


def dstats(T, days, col="R"):
    F = T[T.filled].assign(net_lr8=lambda d: d.net_adj)
    return R6.dstats(F, days, col)
