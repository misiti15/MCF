"""ROUND 10 direction 4: entry order type simulated on real SIP quotes and trades (exits stay market orders at the real
quote, and the LIVE-L b x w market-exit slippage stays in full).
Per entry (date, sym, decision g, side): decision quote = NBBO at g + 2 s (the system's market fill, 'MKT');
the order arrives at Ta = g + 2.5 s (0.5 s latency):
  MKTA    market at the NBBO prevailing at Ta (latency view of MKT).
  MLT0    marketable limit at the decision touch (long: the ask at g + 2 s). Fills at the Ta touch if that is at or
          better than the limit; otherwise it rests at the limit.
  MLT25   as MLT0 with the limit 25 % of the decision spread through the touch (rounded to the cent away from the mid).
  MID     limit at the decision mid (rounded to the cent toward our passive side); marketable at Ta if the opposite
          touch has moved to it, otherwise rests.
Resting orders (lit regular-condition prints strictly after Ta, round-8 r8lib rules; queue ahead = displayed size at
our price at Ta if our price equals the same-side touch, 0 if it improves it, and only through-prints count if it is
behind the touch; our size ceil($10,000 / price); quote sizes are round lots x 100 before 2025-11-03):
  N  a print through our price, or at-price volume >= queue ahead + our size;   P  a print through by >= $0.01 only.
Unfilled after 60 s: 'chase' = market at the NBBO at Ta + 60 s, or 'skip' = no trade.
Adverse selection: side x (mid at Ta + 60 s - fill price) for filled resting orders vs the same for unfilled ones.
  python tick10.py SPLIT entries.parquet out.parquet  (resumable: parts in R10DATA/tick_SPLIT_<name>/).
Educational only - not financial advice."""
import math, sys, time
import numpy as np, pandas as pd
import r10lib as L

SIZE_SWITCH = "2025-11-03"
BAD_TC = set("BCGHLMNOPQRTUVWZ4567 9".replace(" ", "")) | {"6"}
NOTIONAL = 10_000.0
ARR = 500_000_000            # 0.5 s
WAIT = 60 * L.SEC


def quote_full(sym, t_ns, lots):
    for back in (20, 300):
        j = L.get(f"https://data.alpaca.markets/v2/stocks/{sym}/quotes",
                  {"start": L.iso(t_ns - back * L.SEC), "end": L.iso(t_ns), "limit": 30, "feed": "sip", "sort": "desc"})
        for q in j.get("quotes") or []:
            if q["bp"] > 0 and q["ap"] > 0 and q["ap"] > q["bp"] and (q["ap"] - q["bp"]) / q["bp"] < 0.05:
                tq = np.datetime64(q["t"][:26].rstrip("Z"), "ns").astype(np.int64)
                assert tq <= t_ns
                m = 100 if lots else 1
                return q["bp"], q["bs"] * m, q["ap"], q["as"] * m
    return (np.nan,) * 4


def lit_trades(sym, a_ns, b_ns):
    T, P, Z = [], [], []; tok = None
    while True:
        p = {"start": L.iso(a_ns), "end": L.iso(b_ns), "limit": 10000, "feed": "sip"}
        if tok:
            p["page_token"] = tok
        j = L.get(f"https://data.alpaca.markets/v2/stocks/{sym}/trades", p)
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


def filled(tt, pp, ss, side, lim, ahead, q, rule):
    eps = 1e-9
    if not len(tt):
        return False
    if rule == "P":
        return bool(((pp <= lim - 0.01 + eps) if side > 0 else (pp >= lim + 0.01 - eps)).any())
    through = (pp < lim - eps) if side > 0 else (pp > lim + eps)
    at = np.abs(pp - lim) < eps
    cum = np.cumsum(np.where(at, ss, 0.0))
    return bool((through | (at & (cum >= ahead + q))).any())


def sim(e):
    d, sym, g, side, bd, ad = e
    L.assert_open(d)
    lots = d < SIZE_SWITCH
    td = L.open_ns(d) + int(g) * L.MINUTE + L.LAT; ta = td + ARR
    out = {"date": d, "sym": sym, "g": int(g), "side": int(side), "bd": bd, "ad": ad}
    ba, bsa, aa, asa = quote_full(sym, ta, lots)
    bc, _, ac, _ = quote_full(sym, ta + WAIT, lots)
    out.update(ba=ba, bsa=bsa, aa=aa, asa=asa, bc=bc, ac=ac)
    if not (np.isfinite(ba) and np.isfinite(bd) and np.isfinite(bc)):
        out["ok"] = False; return out
    out["ok"] = True
    tt, pp, ss = lit_trades(sym, ta, ta + WAIT)
    q = math.ceil(NOTIONAL / ((ba + aa) / 2))
    spr = ad - bd; mid = (ad + bd) / 2
    lims = {"MLT0": ad if side > 0 else bd,
            "MLT25": math.ceil((ad + 0.25 * spr) * 100 - 1e-6) / 100 if side > 0 else math.floor((bd - 0.25 * spr) * 100 + 1e-6) / 100,
            "MID": math.floor(mid * 100 + 1e-6) / 100 if side > 0 else math.ceil(mid * 100 - 1e-6) / 100}
    for k, lim in lims.items():
        out[f"lim_{k}"] = lim
        opp = aa if side > 0 else ba                               # touch we would take at Ta
        if (side > 0 and opp <= lim + 1e-9) or (side < 0 and opp >= lim - 1e-9):
            out[f"mk_{k}"] = True; out[f"px_{k}"] = opp
            for rule in ("N", "P"):
                out[f"f_{k}_{rule}"] = True
            continue
        out[f"mk_{k}"] = False; out[f"px_{k}"] = lim
        same = ba if side > 0 else aa; ssz = bsa if side > 0 else asa
        if abs(lim - same) < 1e-9:
            ahead = ssz
        elif (side > 0 and lim > same) or (side < 0 and lim < same):
            ahead = 0.0
        else:
            ahead = np.inf
        for rule in ("N", "P"):
            out[f"f_{k}_{rule}"] = filled(tt, pp, ss, side, lim, ahead, q, rule)
    out["ntr"] = len(tt)
    return out


def run(sp, entries, name, workers=24):
    part = L.DATA / f"tick_{sp}_{name}"; part.mkdir(exist_ok=True)
    E = entries[["date", "sym", "g", "side", "bd", "ad"]].drop_duplicates(["date", "sym", "g", "side"]).reset_index(drop=True)
    B = 1000; t0 = time.time()
    for i in range(0, len(E), B):
        f = part / f"{i:07d}.parquet"
        if f.exists():
            continue
        ch = [tuple(x) for x in E.iloc[i:i + B].itertuples(index=False)]
        pd.DataFrame(L.pmap(sim, ch, workers)).to_parquet(f)
        print(name, i + len(ch), "/", len(E), L.STATS, f"{time.time()-t0:.0f}s", flush=True)
    X = pd.concat([pd.read_parquet(f) for f in sorted(part.glob("*.parquet"))], ignore_index=True)
    assert len(X) == len(E)
    return X


def entry_prices(X):
    """entry price per variant / rule / fallback (NaN = no trade) aligned with X."""
    side = X.side.to_numpy()
    out = {"MKT": np.where(side > 0, X.ad, X.bd), "MKTA": np.where(side > 0, X.aa, X.ba)}
    chase = np.where(side > 0, X.ac, X.bc)
    for k in ("MLT0", "MLT25", "MID"):
        for rule in ("N", "P"):
            f = X[f"f_{k}_{rule}"].to_numpy(bool) & X.ok.to_numpy(bool)
            out[f"{k}_{rule}_chase"] = np.where(f, X[f"px_{k}"], chase)
            out[f"{k}_{rule}_skip"] = np.where(f, X[f"px_{k}"], np.nan)
    return out


if __name__ == "__main__":
    sp, fin, fout = sys.argv[1], sys.argv[2], sys.argv[3]
    run(sp, pd.read_parquet(fin), fout.split("/")[-1].split(".")[0]).to_parquet(fout)
