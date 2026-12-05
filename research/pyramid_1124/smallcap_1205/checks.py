"""PREREG_ADD2 CHK-Q (real NBBO re-cost) and CHK-1M (1-minute re-walk) on every T3 book trade. Market-data GET only.
Educational only - not financial advice."""
import json
import numpy as np, pandas as pd
import sclib as L
import scengine as E
from cost_calib import quote_at

RES = L.SCD / "res"


def t3_book():
    T = pd.concat([pd.read_parquet(RES / "T3_base.parquet"), pd.read_parquet(RES / "T3_add1.parquet")], ignore_index=True)
    B = E.book(T)
    assert B.date.max() <= "2022-12-30"
    return B.reset_index(drop=True)


def hm(minutes):
    return f"{9 + (30 + minutes) // 60:02d}:{(30 + minutes) % 60:02d}"


def chk_q(B):
    jobs = [(r.date, r.sym, hm(5 * r.j0)) for r in B.itertuples()] + [(r.date, r.sym, hm(5 * (r.j1 + 1))) for r in B.itertuples()]
    res = L.pmap(lambda j: quote_at(j[1], f"{j[0]} {j[2]}"), jobs, 16)
    n = len(B)
    B = B.copy(); B["sp_e"] = res[:n]; B["sp_x"] = res[n:]
    px = np.maximum(B.e.to_numpy(float), 5.0)
    bor = np.where(B.side < 0, 1.2 / B.wbps, 0.0)
    livel = B.gross - E.L4.livel_cost(px, B.wbps.to_numpy(float), B.kind.to_numpy()) - bor
    B["scq"] = livel - (0.5 * B.sp_e + 0.5 * B.sp_x * np.where(B.kind == "stop", 2.0, 1.0)) / B.wbps
    return B


def bars1(day, syms):
    L.assert_open(day)
    s = pd.Timestamp(f"{day} 09:30", tz=L.TZ).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    e = pd.Timestamp(f"{day} 15:59", tz=L.TZ).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    o_ns = pd.Timestamp(f"{day} 09:30", tz=L.TZ).tz_convert("UTC").value
    rows = []; tok = None
    while True:
        p = {"symbols": ",".join(syms), "timeframe": "1Min", "start": s, "end": e, "feed": "sip", "limit": 10000, "adjustment": "split"}
        if tok: p["page_token"] = tok
        j = L.get("https://data.alpaca.markets/v2/stocks/bars", p)
        for sym, bl in (j.get("bars") or {}).items():
            for x in bl:
                rows.append((sym, x["t"], x["o"], x["h"], x["l"], x["c"]))
        tok = j.get("next_page_token")
        if not tok: break
    df = pd.DataFrame(rows, columns=["sym", "t", "o", "h", "l", "c"])
    df["m"] = (pd.to_datetime(df.t, utc=True).astype("int64") - o_ns) // 60_000_000_000
    return df.drop(columns="t")


def walk1(g, r, ex):
    g = g[g.m >= 5 * r.j0].sort_values("m")
    last = 385 if ex != "t1s1" else min(385, 5 * (r.k + 13))
    g = g[g.m < last]
    if not len(g):
        return np.nan
    s, R = r.side, r.R
    e = float(g.o.iloc[0]); stop = e - s * R; tgt = e + s * R if ex == "t1s1" else None
    thr = max(0.01, 0.0003 * e); best = e
    for o, h, l in zip(g.o.to_numpy(), g.h.to_numpy(), g.l.to_numpy()):
        if s > 0:
            if o <= stop: return (o - e) / R
            if l <= stop: return (stop - e) / R
            if tgt is not None and h >= tgt + thr: return 1.0
            if ex == "holdtr":
                best = max(best, h)
                if best >= e + R: stop = max(stop, best - R)
        else:
            if o >= stop: return (e - o) / R
            if h >= stop: return (e - stop) / R
            if tgt is not None and l <= tgt - thr: return 1.0
            if ex == "holdtr":
                best = min(best, l)
                if best <= e - R: stop = min(stop, best + R)
    return s * (float(g.c.iloc[-1]) - e) / R


def chk_1m(B):
    out = np.full(len(B), np.nan)
    for day, g in B.groupby("date"):
        b = bars1(day, sorted(set(g.sym)))
        for i, r in zip(g.index, g.itertuples()):
            spec = E.CFG.get(r.cfg) or E.EXTRA_CFG[r.cfg][:4]
            out[i] = walk1(b[b.sym == r.sym], r, spec[1])
    return out


if __name__ == "__main__":
    B = t3_book()
    B = chk_q(B)
    B["g1m"] = chk_1m(B)
    B.to_parquet(RES / "T3_book_checks.parquet", index=False)
    o = {}
    for cid, g in B.groupby("cfg"):
        cm = np.array([E.SPREAD[E.cell(p, a)]["mean_bps"] for p, a in zip(g.pc, g.adv20)])
        o[cid] = dict(n=len(g), model_spread_bps=round(float(cm.mean()), 1),
                      real_spread_entry_bps=round(float(g.sp_e.mean()), 1), real_spread_exit_bps=round(float(g.sp_x.mean()), 1),
                      sc_model=round(float(g.sc.mean()), 4), sc_realquotes=round(float(g.scq.mean()), 4),
                      gross_5m=round(float(g.gross.mean()), 4), gross_1m=round(float(g.g1m.mean()), 4))
    cm = np.array([E.SPREAD[E.cell(p, a)]["mean_bps"] for p, a in zip(B.pc, B.adv20)])
    o["ALL"] = dict(n=len(B), model_spread_bps=round(float(cm.mean()), 1), real_spread_entry_bps=round(float(B.sp_e.mean()), 1),
                    real_spread_exit_bps=round(float(B.sp_x.mean()), 1), sc_model=round(float(B.sc.mean()), 4),
                    sc_realquotes=round(float(B.scq.mean()), 4), gross_5m=round(float(B.gross.mean()), 4),
                    gross_1m=round(float(B.g1m.mean()), 4), missing_quotes=int(B.sp_e.isna().sum() + B.sp_x.isna().sum()))
    json.dump(o, open("out/checks_t3.json", "w"), indent=1)
    print(pd.DataFrame(o).T.to_string()); print(L.STATS)
