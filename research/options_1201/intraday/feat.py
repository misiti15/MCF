"""Underlying features at every decision minute g = 5..150 (09:35..12:00 ET) for every name-day, plus the Part-A
outcomes from g to 15:30.  A decision at g uses bars m < g only (bar m covers [m, m+1) minutes after 09:30).
    python feat.py SPLIT -> OIDATA/feat_SPLIT.parquet
Features: gap (open vs prior close, % and in ATR14), prior-day range / ATR, opening-range state (5 and 15 min),
VWAP side (distance in sigma), return since open (z), strength vs sector SPDR (SPY for QQQ/IWM; none for SPY),
RVOL (cum. volume since open vs the 20-session mean of the same window), Market Compass (SPY % from open, SPY vs
prior close), day of week, FOMC / CPI day.  Outcomes (Part A only, never used as inputs): close at 15:29 bar
(~15:30) vs decision price, max favourable / adverse excursion g..15:30 from 1-minute highs / lows.
Educational only - not financial advice."""
import sys
import numpy as np
import pandas as pd
import idlib as L

GS = np.arange(5, 151)


def mat(Ud, syms):
    M = {}
    for f in ("o", "h", "l", "c", "v", "vw"):
        X = np.full((len(syms), 390), np.nan)
        for i, s in enumerate(syms):
            g = Ud.get(s)
            if g is not None:
                X[i, g.m.to_numpy()] = g[f].to_numpy()
        M[f] = X
    c = pd.DataFrame(M["c"].T).ffill().bfill().T.to_numpy()
    for f in ("o", "h", "l", "vw"):
        M[f] = np.where(np.isnan(M[f]), c, M[f])
    M["c"] = c; M["v"] = np.nan_to_num(M["v"])
    return M


def main(sp):
    U = pd.read_parquet(L.DATA / f"ubars_{sp}.parquet")
    D = pd.read_parquet(L.DATA / f"udaily_{sp}.parquet").sort_values(["sym", "date"])
    # daily features known at the open of each date
    D["pc"] = D.groupby("sym").c.shift(1)
    tr = np.maximum(D.h - D.l, np.maximum((D.h - D.pc).abs(), (D.l - D.pc).abs()))
    D["atr"] = tr.groupby(D.sym).transform(lambda x: x.rolling(14, min_periods=5).mean().shift(1))
    lr = np.log(D.c / D.pc)
    D["rv20"] = lr.groupby(D.sym).transform(lambda x: x.rolling(20, min_periods=5).std().shift(1)) * np.sqrt(252)
    D["prng"] = ((D.h - D.l).groupby(D.sym).shift(1)) / D.atr
    Dd = D.set_index(["sym", "date"])
    days = sorted(U.date.unique())
    syms = L.USYMS
    ix = {s: i for i, s in enumerate(syms)}
    cumv_hist = {s: [] for s in L.NAMES}
    out = []
    for d in days:
        Ud = {s: g for s, g in U[U.date == d].groupby("sym")}
        if "SPY" not in Ud:
            continue
        M = mat(Ud, syms)
        c, h, lo, v = M["c"], M["h"], M["l"], M["v"]
        o930 = M["o"][:, 0]
        tp = (h + lo + c) / 3
        vwap = np.cumsum(tp * v, 1) / np.maximum(np.cumsum(v, 1), 1e-9)
        cv = np.cumsum(v, 1)
        ret_o = c / o930[:, None] - 1
        isp = ix["SPY"]
        spy_pc = Dd.pc.get(("SPY", d), np.nan)
        for n in L.NAMES:
            i = ix[n]
            if n not in Ud or (n, d) not in Dd.index:
                continue
            r = Dd.loc[(n, d)]
            pc, atr, rv = r.pc, r.atr, r.rv20
            if not (pc > 0 and atr > 0 and rv > 0):
                continue
            sec = ix[L.SECTOR[n]]
            hist = cumv_hist[n][-20:]
            avgcv = np.mean(hist, 0) if len(hist) >= 5 else None
            sig_m = rv / np.sqrt(252 * 390)                     # per-minute vol from RV20
            h5, l5 = h[i, :5].max(), lo[i, :5].min()
            h15, l15 = h[i, :15].max(), lo[i, :15].min()
            cl = c[i]
            j = GS - 1                                          # last closed bar
            px = cl[j]
            # outcomes to 15:30 (bar 359 close) and excursions over bars g..359
            end = cl[359]
            hh = np.array([h[i, g:360].max() for g in GS]); ll = np.array([lo[i, g:360].min() for g in GS])
            rec = pd.DataFrame({
                "name": n, "date": d, "g": GS, "px": px, "atr": atr, "atr_pct": atr / pc, "rv20": rv,
                "gap": o930[i] / pc - 1, "gap_atr": (o930[i] - pc) / atr, "prng": r.prng,
                "orb5": np.where(px > h5, 1, np.where(px < l5, -1, 0)),
                "orb15": np.where(GS >= 15, np.where(px > h15, 1, np.where(px < l15, -1, 0)), 0),
                "vwz": (px - vwap[i, j]) / (px * sig_m * np.sqrt(GS)),
                "ret_o": ret_o[i, j], "z_ret": ret_o[i, j] / (sig_m * np.sqrt(GS)),
                "rs": (ret_o[i, j] - ret_o[sec, j]) if n != "SPY" else np.nan,
                "rvol": (cv[i, j] / avgcv[j]) if avgcv is not None else np.nan,
                "spy_o": ret_o[isp, j], "spy_pc": c[isp, j] / spy_pc - 1 if spy_pc > 0 else np.nan,
                "dow": pd.Timestamp(d).weekday(), "fomc": int(d in L.FOMC), "cpi": int(d in L.CPI),
                "mv": end / px - 1, "mfe_up": hh / px - 1, "mfe_dn": ll / px - 1})
            rec["z_rs"] = rec.rs / (sig_m * np.sqrt(GS))
            out.append(rec)
            cumv_hist[n].append(cv[i])
    F = pd.concat(out, ignore_index=True)
    for col in ("px", "atr", "atr_pct", "rv20", "gap", "gap_atr", "prng", "vwz", "ret_o", "z_ret", "rs", "rvol", "spy_o",
                "spy_pc", "mv", "mfe_up", "mfe_dn", "z_rs"):
        F[col] = F[col].astype("float32")
    F.to_parquet(L.DATA / f"feat_{sp}.parquet")
    print(sp, len(F), F.date.nunique(), "days")


if __name__ == "__main__":
    main(sys.argv[1])
