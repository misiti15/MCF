"""ROUND 10: decision rows for every pool name at every decision time 10:00..11:30 (every 15 min), with the exit time
of every exit rule for both sides.
Features use only bars that closed before the decision (bar m covers [m, m+1) minutes after 09:30; the decision at g
uses bars m < g). Round-9 indicators plus z-scores of the stable momentum inputs:
  z_rs  = rs_sec / (sigma30 sqrt g)     z_ret = return since open / (sigma30 sqrt g)
  vwap  = (close - VWAP) / (close sigma30)            orb = +1 above / -1 below the 15-minute opening range, else 0
Exit rules (all checked on the 5-minute grid G5 at the close of the bar before the check; the exit fills at the real
NBBO at the check time + 2 s; every rule also has the 15:55 time stop):
  T60 / T120 / T240   time stop after 60 / 120 / 240 minutes (round-9 cap: g + H <= 15:45 else 15:55)
  TC                  15:55
  TR1 / TR2 / TR3     trailing stop: close retraces k x sigma30 x sqrt(60) (k = 1 / 2 / 3) from the best 1-minute
                      close since entry (entry close included)
  VW                  VWAP loss: close on the wrong side of the session VWAP, first check >= 15 minutes after entry
  VWTR2               VW or TR2, whichever first
  ST                  hard stop: close moves against the trade by sigma30 x sqrt(minutes to 15:55) (= 0.5 R unit)
  python feat10.py SPLIT -> R10DATA/rows_SPLIT.parquet. Educational only - not financial advice."""
import sys, time
import numpy as np, pandas as pd
import r10lib as L

RULES = ["T60", "T120", "T240", "TC", "TR1", "TR2", "TR3", "VW", "VWTR2", "ST"]
G5 = np.array(L.G5)


def ema(x, span):
    a = 2.0 / (span + 1)
    out = np.empty_like(x); out[:, 0] = x[:, 0]
    for j in range(1, x.shape[1]):
        out[:, j] = out[:, j - 1] + a * (x[:, j] - out[:, j - 1])
    return out


def tstop(g, H):
    return g + H if g + H <= 375 else 385


def exits(ci, vi, g, s, sig):
    """exit grid minute for every rule for one name, decision g, side s. ci / vi: 1-minute closes / VWAP (390)."""
    q = G5[G5 > g]
    cq = ci[q - 1]; vq = vi[q - 1]
    e0 = ci[g - 1]
    path = ci[g - 1:]                                  # entry close and every later close
    run = np.maximum.accumulate(path) if s > 0 else np.minimum.accumulate(path)
    best = run[q - 1 - (g - 1)]
    mv = s * (cq / best - 1)
    out = {"T60": tstop(g, 60), "T120": tstop(g, 120), "T240": tstop(g, 240), "TC": 385}

    def first(mask):
        k = np.flatnonzero(mask)
        return int(q[k[0]]) if len(k) else 385
    for k in (1, 2, 3):
        out[f"TR{k}"] = first(mv <= -k * sig * np.sqrt(60))
    out["VW"] = first((s * (cq - vq) < 0) & (q >= g + 15))
    out["VWTR2"] = min(out["VW"], out["TR2"])
    out["ST"] = first(s * (cq / e0 - 1) <= -sig * np.sqrt(385 - g))
    return out


def build(sp):
    P = pd.read_parquet(L.DATA / f"pool_{sp}.parquet")
    I = pd.read_parquet(L.DATA / f"inplay_{sp}.parquet")
    keep = ["date", "sym", "pc", "gap", "beta", "bsec", "sector", "adv_sh", "k_agap", "k_gapz", "k_rv15", "k_pm",
            "k_rx", "k_comp", "comp"]
    P = P.merge(I[keep], on=["date", "sym"], how="left")
    BA = pd.read_parquet(L.DATA / f"bars_{sp}.parquet")
    BAd = {d: g for d, g in BA.groupby("date")}
    out = []; t0 = time.time()
    for n, (d, pg) in enumerate(P.groupby("date")):
        bd = BAd.get(d)
        if bd is None:
            continue
        syms = list(pg.sym); allsyms = syms + L.ETFS
        bb = {s: g for s, g in bd.groupby("sym")}
        M = L.L9.to_matrix({s: bb[s] for s in allsyms if s in bb}, allsyms)
        c0 = M["c"]; miss = np.isnan(c0)
        fv = np.where(miss.all(1), 390, np.argmax(~miss, 1))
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
        spyi = ix["SPY"]
        for row in pg.itertuples(index=False):
            i = ix[row.sym]
            if miss[i].all():
                continue
            sec = row.sector if isinstance(row.sector, str) else "SPY"
            seci = ix.get(sec, spyi)
            beta = row.beta if np.isfinite(row.beta) else 1.0
            bsec = row.bsec if np.isfinite(row.bsec) else 1.0
            for g in L.DEC:
                j = g - 1
                if j < fv[i] or j < fv[spyi] or j < fv[seci]:
                    continue
                s30 = sig[i, j]
                if not np.isfinite(s30):
                    continue
                s30 = max(s30, 1e-4)                   # floor 1 bp / minute (flat stretches give sigma ~ 0)
                broke_dn = lod[i, j] < l15[i]; broke_up = hod[i, j] > h15[i]
                rec = {"date": d, "sym": row.sym, "g": g, "px": c[i, j], "sig_bps": s30 * 1e4, "gap": row.gap,
                       "vwap": (c[i, j] - vwap[i, j]) / (c[i, j] * s30),
                       "orb": 1 if c[i, j] > h15[i] else (-1 if c[i, j] < l15[i] else 0),
                       "ofail": (1 if (broke_dn and c[i, j] > l15[i]) else 0) - (1 if (broke_up and c[i, j] < h15[i]) else 0),
                       "ret_o": ret_o[i, j], "rs_spy": ret_o[i, j] - beta * ret_o[spyi, j],
                       "rs_sec": ret_o[i, j] - ret_o[seci, j],
                       "rvt": (cv[i, j] - (cv[i, j - 15] if j >= 15 else 0)) / max(cv[i, j] / (j + 1) * 15, 1e-9),
                       "cumrv": cv[i, j] / row.adv_sh, "ema": np.sign(e20[i, j] - e60[i, j]),
                       "r15": (c[i, j] / c[i, j - 15] - 1) / (s30 * np.sqrt(15)), "spy": ret_o[spyi, j],
                       "beta": beta, "bsec": bsec, "sector": sec,
                       "spy_px": c[spyi, j], "spy_sig_bps": sig[spyi, j] * 1e4,
                       "sec_px": c[seci, j], "sec_sig_bps": sig[seci, j] * 1e4}
                for k in ("k_agap", "k_gapz", "k_rv15", "k_pm", "k_rx", "k_comp", "comp"):
                    rec[k] = getattr(row, k)
                for s, tag in ((1, "L"), (-1, "S")):
                    for r, q in exits(c[i], vwap[i], g, s, s30).items():
                        rec[f"x_{r}_{tag}"] = q
                out.append(rec)
        if n % 25 == 0:
            print(sp, d, len(out), f"{time.time()-t0:.0f}s", flush=True)
    R = pd.DataFrame(out)
    R["z_rs"] = R.rs_sec / (R.sig_bps / 1e4 * np.sqrt(R.g))
    R["z_ret"] = R.ret_o / (R.sig_bps / 1e4 * np.sqrt(R.g))
    spyb = BA[BA.sym == "SPY"].sort_values(["date", "m"]).groupby("date").agg(o=("o", "first"), c=("c", "last"))
    oc = spyb.c / spyb.o - 1
    dt = pd.Series(np.where(oc > 0.003, "up", np.where(oc < -0.003, "down", "flat")), index=oc.index)
    R["daytype"] = R.date.map(dt)
    for c_ in [c_ for c_ in R.columns if c_.startswith("x_")]:
        R[c_] = R[c_].astype(np.int16)
    R.to_parquet(L.DATA / f"rows_{sp}.parquet")
    print(sp, len(R), "rows", R.date.nunique(), "days", f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    build(sys.argv[1])
