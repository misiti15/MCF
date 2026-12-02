"""ROUND 9: decision rows for every pool name at every decision time 09:45..15:00 (every 15 minutes).
Features use only bars that closed at or before the decision time (Alpaca bar timestamps are bar starts, so bar m
covers [m, m+1) minutes after 09:30 and the decision at grid g uses bars m < g). Labels use the real NBBO at
g + 2 s (entry) and at the exit grid time + 2 s.
Features (indicators MCF already uses, all intraday, all signed so +1 = long):
  gap     sign of open / prior close - 1                      vwap   (close - session VWAP) / (close x sigma30)
  orb     +1 above the 15-minute opening-range high, -1 below its low, 0 inside
  ofail   +1 if the day broke below the OR low and is back above it (failed breakdown), -1 the mirror, else 0
  rs_spy  return since open - beta60 x SPY return since open  rs_sec same vs the best-correlated SPDR sector
  rvt     last-15-minute volume / average 15-minute volume so far (unsigned)   cumrv  volume so far / ADV20 shares
  ema     sign(EMA20 - EMA60 of 1-minute closes since open)  pb     (close - EMA20) / (close x sigma30)
  r15     last-15-minute return / (sigma30 x sqrt 15)        spy    SPY return since open (market trend)
  pos     (close - low of day) / (high - low of day)
Labels per hold H in {15, 30, 60, 120, 240, close}: exit grid = g + H, capped at 15:55 ('close' = 15:55).
  python feat9.py SPLIT -> R9DATA/rows_SPLIT.parquet. Educational only - not financial advice."""
import sys, time
import numpy as np, pandas as pd
import r9lib as L

HOLDS = (15, 30, 60, 120, 240, "close")
DEC = [g for g in L.GRID if g <= 330]


def ema(x, span):
    a = 2.0 / (span + 1)
    out = np.empty_like(x); out[:, 0] = x[:, 0]
    for j in range(1, x.shape[1]):
        out[:, j] = out[:, j - 1] + a * (x[:, j] - out[:, j - 1])
    return out


def build(sp):
    P = pd.read_parquet(L.DATA / f"pool_{sp}.parquet")
    I = pd.read_parquet(L.DATA / f"inplay_{sp}.parquet")
    keep = ["date", "sym", "pc", "gap", "beta", "sector", "adv_sh", "atr_pct", "k_agap", "k_gapz", "k_rv15", "k_pm",
            "k_rx", "k_comp", "comp"]
    P = P.merge(I[keep], on=["date", "sym"], how="left")
    BA = pd.read_parquet(L.DATA / f"bars_{sp}.parquet")
    Q = pd.read_parquet(L.DATA / f"quotes_{sp}.parquet")
    Qd = {k: g for k, g in Q.groupby("date")}
    out = []
    t0 = time.time()
    for n, (d, pg) in enumerate(P.groupby("date")):
        bd = BA[BA.date == d]
        syms = list(pg.sym)
        allsyms = syms + L.ETFS
        bb = {s: g for s, g in bd.groupby("sym")}
        M = L.to_matrix({s: bb[s] for s in allsyms if s in bb}, allsyms)
        c0 = M["c"]; miss = np.isnan(c0)
        # leading gaps (before a name's first bar) are back-filled with the first bar's close; decisions before the
        # first bar are skipped below, so no value from after a decision time enters its features
        fv = np.where(np.isnan(c0).all(1), 390, np.argmax(~np.isnan(c0), 1))
        c = pd.DataFrame(c0.T).ffill().bfill().T.to_numpy().astype(float)
        h = np.where(miss, c, M["h"]); lo = np.where(miss, c, M["l"]); v = np.where(miss, 0.0, M["v"])
        o930 = np.where(np.isnan(M["o"][:, 0]), c[:, 0], M["o"][:, 0])
        with np.errstate(divide="ignore", invalid="ignore"):
            lr = np.zeros_like(c); lr[:, 1:] = np.log(c[:, 1:] / c[:, :-1])
            sig = pd.DataFrame(lr.T).rolling(30, min_periods=10).std().T.to_numpy()
            tp = (h + lo + c) / 3
            vwap = np.cumsum(tp * v, 1) / np.maximum(np.cumsum(v, 1), 1e-9)
            cv = np.cumsum(v, 1)
            e20, e60 = ema(c, 20), ema(c, 60)
            hod = np.maximum.accumulate(h, 1); lod = np.minimum.accumulate(lo, 1)
            h15 = np.nanmax(h[:, :15], 1); l15 = np.nanmin(lo[:, :15], 1)
            ret_o = c / o930[:, None] - 1
        ix = {s: i for i, s in enumerate(allsyms)}
        qd = Qd.get(d)
        qb = {(s, g): (b, a) for s, g, b, a in zip(qd.sym, qd.g, qd.bid, qd.ask)} if qd is not None else {}
        spyi = ix["SPY"]
        for r, row in enumerate(pg.itertuples(index=False)):
            i = ix[row.sym]
            if np.isnan(c0[i]).all():
                continue
            seci = ix.get(row.sector, spyi) if isinstance(row.sector, str) else spyi
            beta = row.beta if np.isfinite(row.beta) else 1.0
            for g in DEC:
                j = g - 1
                if j < fv[i] or j < fv[spyi]:
                    continue
                si = seci if j >= fv[seci] else spyi
                bq, aq = qb.get((row.sym, g), (np.nan, np.nan))
                if not np.isfinite(bq):
                    continue
                s30 = sig[i, j]
                if not np.isfinite(s30) or s30 <= 0:
                    continue
                broke_dn = lod[i, j] < l15[i]; broke_up = hod[i, j] > h15[i]
                rec = {"date": d, "sym": row.sym, "kind": row.kind, "g": g, "px": c[i, j], "sig_bps": s30 * 1e4,
                       "gap": row.gap, "vwap": (c[i, j] - vwap[i, j]) / (c[i, j] * s30),
                       "orb": 1 if c[i, j] > h15[i] else (-1 if c[i, j] < l15[i] else 0),
                       "ofail": (1 if (broke_dn and c[i, j] > l15[i]) else 0) - (1 if (broke_up and c[i, j] < h15[i]) else 0),
                       "ret_o": ret_o[i, j], "rs_spy": ret_o[i, j] - beta * ret_o[spyi, j],
                       "rs_sec": ret_o[i, j] - ret_o[si, j],
                       "rvt": (cv[i, j] - (cv[i, j - 15] if j >= 15 else 0)) / max(cv[i, j] / (j + 1) * 15, 1e-9),
                       "cumrv": cv[i, j] / row.adv_sh, "ema": np.sign(e20[i, j] - e60[i, j]),
                       "pb": (c[i, j] - e20[i, j]) / (c[i, j] * s30),
                       "r15": (c[i, j] / c[i, j - 15] - 1) / (s30 * np.sqrt(15)) if j >= 15 else np.nan,
                       "spy": ret_o[spyi, j], "pos": (c[i, j] - lod[i, j]) / max(hod[i, j] - lod[i, j], 1e-9),
                       "bid": bq, "ask": aq}
                for H in HOLDS:
                    x = 385 if H == "close" else (g + H if g + H <= 375 else 385)
                    xb, xa = qb.get((row.sym, x), (np.nan, np.nan))
                    rec[f"xb_{H}"] = xb; rec[f"xa_{H}"] = xa; rec[f"hm_{H}"] = x - g
                for k in ("k_agap", "k_gapz", "k_rv15", "k_pm", "k_rx", "k_comp", "comp", "beta"):
                    rec[k] = getattr(row, k)
                out.append(rec)
        if n % 25 == 0:
            print(d, len(out), f"{time.time()-t0:.0f}s", flush=True)
    R = pd.DataFrame(out)
    # SPY open->close day type (+-0.3 %), from the bars (decision-free, used only for reporting splits)
    spyb = BA[BA.sym == "SPY"].sort_values(["date", "m"]).groupby("date").agg(o=("o", "first"), c=("c", "last"))
    oc = spyb.c / spyb.o - 1
    dt = pd.Series(np.where(oc > 0.003, "up", np.where(oc < -0.003, "down", "flat")), index=oc.index)
    R["daytype"] = R.date.map(dt)
    R.to_parquet(L.DATA / f"rows_{sp}.parquet")
    print(sp, len(R), "rows", f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    build(sys.argv[1])
