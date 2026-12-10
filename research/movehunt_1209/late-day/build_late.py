"""Late-day decision-bar table for the Move Hunt LATE-DAY family (2026-12-10). Research-only, read-only.
Source: 2-year screen data = E2 lab frames (bars 09:50..15:00, research/history2y/data/frames) + the CWT test_b headtail
bars 15:05..15:55 (research/bdi/cwt/test_b/data/headtail.parquet; the EODREV1 / swing1118-L15 tail source).
For every LIQUID symbol-day (pack precursors `liquid`) and every 5-min decision bar close 14:00..15:30 it stores
decision-time features, forward move labels to 15:55 (moves.py v1 h90 definition, capped 15:55) and exit outcomes:
  - lab geometries t1s1 / t05s1 / t1s05 (precomputed in the frames; decisions <= 15:00 only), production cost via gates.prod_r
  - EOD-s1 / EOD-s2: stop 1R / 2R (R = 0.25 x atr_d) checked on later 5-min lows/highs (stop fill + 2c as gates), else the 15:55
    bar close; production costs = gates constants (1c + 1bp per side, x tod_cost_mult on entry, +2c on stop) - the EODREV1 tail
    engine pattern with the harness's cost function, no target.
Locked block 2024-11-01..2025-02-28 never read (lib.months() open months; asserted on every load). Educational only - not financial advice.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF/research/history2y"); sys.path.insert(0, "/home/user/MCF")
import lib  # noqa
from mcf.research.gates import SLIP_PS, SLIP_BPS, STOP_EXTRA, tod_cost_mult, prod_r  # noqa

OUT = Path(__file__).resolve().parent / "data"; OUT.mkdir(exist_ok=True)
PACK = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/pack")
HT = "/home/user/MCF/research/bdi/cwt/test_b/data/headtail.parquet"
LK = ("2024-11-01", "2025-02-28")
BARS = [t for t in range(950, 1600, 5) if t % 100 < 60]      # bar-close HHMM 09:50..15:55
BARS = [t for t in BARS if t <= 1555]
DEC = [t for t in BARS if 1400 <= t <= 1530]
IDX = {t: i for i, t in enumerate(BARS)}
def mins(t): return (t // 100) * 60 + t % 100

PC = ["symbol", "date", "liquid", "tradable", "earn_event", "earn_win4", "letf_or_inverse", "shortable_etb", "sector_etf", "gap",
      "ret_1d", "ret_5d", "prev_rvol", "or_range_atr", "atr_pct_d", "split"]
P = pd.read_csv(PACK / "precursors.csv.gz", usecols=PC, low_memory=False)
P = P[P.liquid.astype(bool)].copy()
FC = ["symbol", "date", "tod", "close", "high", "low", "atr_d", "fromOpen", "vwapDistPct", "rsi5", "volumeRatio", "volumeSurge",
      "dist_hod_atr", "dist_lod_atr", "sma20_dist_pct", "adv20"] + [f"{k}_{s}_{g}" for k in ("r", "win") for s in ("long", "short") for g in ("t1s1", "t05s1", "t1s05")]
ETF = ["SPY", "QQQ", "XLK", "XLF", "XLE", "XLI", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "SMH", "XBI", "KRE", "IGV", "GDX"]

for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    of = OUT / f"late_{m}.parquet"
    if of.exists():
        continue
    f = lib.load_month(m, columns=FC); f["symbol"] = f.symbol.astype(str); f["date"] = f.date.astype(str)
    assert not f.date.between(*LK).any()
    a = pd.Timestamp(m + "-01")
    h = pd.read_parquet(HT, filters=[("date", ">=", a), ("date", "<", a + pd.offsets.MonthBegin(1)), ("tod", ">=", 1505)])
    h["symbol"] = h.symbol.astype(str); h["date"] = pd.to_datetime(h.date).dt.strftime("%Y-%m-%d")
    assert not h.date.between(*LK).any()
    h = h.rename(columns={"h": "high", "l": "low", "c": "close"})
    # vwap for frame bars from vwapDistPct
    f["vwap"] = f.close / (1 + f.vwapDistPct / 100)
    keys = f[f.tod == 1500][["symbol", "date", "close", "fromOpen", "atr_d", "dist_hod_atr", "dist_lod_atr", "adv20"]]
    keys = keys[keys.atr_d > 0]
    ETFd = keys[keys.symbol.isin(ETF)]
    liq = P[["symbol", "date"]].assign(_l=1)
    keys = keys.merge(liq, on=["symbol", "date"])
    allb = pd.concat([f[["symbol", "date", "tod", "close", "high", "low", "vwap"]], h[["symbol", "date", "tod", "close", "high", "low", "vwap"]]])
    allb = allb[allb.tod.isin(BARS)]
    # wide matrices for liquid symbol-days + ETFs
    sd = pd.concat([keys[["symbol", "date"]], ETFd[["symbol", "date"]]]).drop_duplicates().reset_index(drop=True)
    sd["k"] = np.arange(len(sd))
    allb = allb.merge(sd, on=["symbol", "date"])
    n, B = len(sd), len(BARS)
    W = {c: np.full((n, B), np.nan, np.float64) for c in ("close", "high", "low", "vwap")}
    bi = allb.tod.map(IDX).to_numpy(); ki = allb.k.to_numpy()
    for c in W:
        W[c][ki, bi] = allb[c].to_numpy(float)
    # forward-fill closes / vwap over missing bars (no trade bars); highs/lows missing = NaN (ignored)
    for c in ("close", "vwap"):
        W[c] = pd.DataFrame(W[c]).ffill(axis=1).to_numpy()
    k15 = sd.merge(keys, on=["symbol", "date"], how="left")
    e15 = sd.merge(ETFd, on=["symbol", "date"], how="left")
    c1500 = np.where(np.isfinite(k15.close), k15.close, e15.close); fo1500 = np.where(np.isfinite(k15.fromOpen), k15.fromOpen, e15.fromOpen)
    atr = np.where(np.isfinite(k15.atr_d), k15.atr_d, e15.atr_d)
    opn = c1500 / (1 + fo1500 / 100)
    # running HOD/LOD: bars from 09:50 plus the pre-09:50 extremes implied by dist at 09:50
    f950 = f[f.tod == 950][["symbol", "date", "close", "dist_hod_atr", "dist_lod_atr", "atr_d"]]
    f950 = sd.merge(f950, on=["symbol", "date"], how="left")
    hod0 = (f950.close + f950.dist_hod_atr * f950.atr_d).to_numpy(); lod0 = (f950.close - f950.dist_lod_atr * f950.atr_d).to_numpy()
    hi = np.fmax.accumulate(np.column_stack([hod0, np.nan_to_num(W["high"], nan=-np.inf)]), axis=1)[:, 1:]
    lo = np.fmin.accumulate(np.column_stack([lod0, np.nan_to_num(W["low"], nan=np.inf)]), axis=1)[:, 1:]
    # bar index of the latest new LOD / HOD (age)
    Lh = np.nan_to_num(W["low"], nan=np.inf); Hh = np.nan_to_num(W["high"], nan=-np.inf)
    newlo = np.zeros((n, B), bool); newhi = np.zeros((n, B), bool)
    newlo[:, 0] = Lh[:, 0] <= lod0; newhi[:, 0] = Hh[:, 0] >= hod0
    newlo[:, 1:] = Lh[:, 1:] <= lo[:, :-1]; newhi[:, 1:] = Hh[:, 1:] >= hi[:, :-1]
    def last_true_idx(M):
        ix = np.where(M, np.arange(B)[None, :], -1)
        return np.maximum.accumulate(ix, axis=1)
    lo_i = last_true_idx(newlo); hi_i = last_true_idx(newhi)
    sym = sd.symbol.to_numpy()
    # ETF / SPY fromOpen per bar (for sector-relative move)
    fo_all = (W["close"] / opn[:, None] - 1) * 100
    etf_fo = {}
    for e in ETF:
        r = np.flatnonzero(sym == e)
        for j in r:
            etf_fo[(e, sd.date.iat[j])] = fo_all[j]
    liqmask = np.isfinite(k15.close.to_numpy()) & (k15._l.to_numpy() == 1)
    rows = []
    p1 = P[P.date.str.startswith(m)]
    for t in DEC:
        j = IDX[t]
        c = W["close"][:, j]
        # forward window: bars j+1 .. min(j+18, end)  (90 min = 18 bars), capped at 15:55
        j2 = min(j + 18, B - 1)
        fh = np.nanmax(W["high"][:, j + 1:j2 + 1], axis=1) if j < B - 1 else np.full(n, np.nan)
        fl = np.nanmin(W["low"][:, j + 1:j2 + 1], axis=1) if j < B - 1 else np.full(n, np.nan)
        up = (fh - c) / atr; dn = (c - fl) / atr
        cl = W["close"][:, B - 1]
        toc = (cl - c) / atr
        # EOD stop exits
        R = 0.25 * atr
        res = {}
        mlo = np.nanmin(W["low"][:, j + 1:], axis=1); mhi = np.nanmax(W["high"][:, j + 1:], axis=1)
        em = float(tod_cost_mult(np.array([t]))[0])
        for k in (1, 2):
            st_l = mlo <= c - k * R; px_l = np.where(st_l, c - k * R - STOP_EXTRA, cl)
            res[f"r_long_eods{k}"] = (px_l - c) / R - ((SLIP_PS + c * SLIP_BPS) * em + SLIP_PS + px_l * SLIP_BPS) / R
            st_s = mhi >= c + k * R; px_s = np.where(st_s, c + k * R + STOP_EXTRA, cl)
            res[f"r_short_eods{k}"] = (c - px_s) / R - ((SLIP_PS + c * SLIP_BPS) * em + SLIP_PS + px_s * SLIP_BPS) / R
        fo = (c / opn - 1) * 100
        d = pd.DataFrame({"symbol": sym, "date": sd.date.to_numpy(), "tod": t, "close": c, "atr_d": atr, "fo": fo,
                          "fo_atr": (c - opn) / atr, "vwd_atr": (c - W["vwap"][:, j]) / atr,
                          "dhod": (hi[:, j] - c) / atr, "dlod": (c - lo[:, j]) / atr, "rng_atr": (hi[:, j] - lo[:, j]) / atr,
                          "lod_age": (j - lo_i[:, j]) * 5, "hod_age": (j - hi_i[:, j]) * 5,
                          "ret30_atr": (c - W["close"][:, max(j - 6, 0)]) / atr, "ret60_atr": (c - W["close"][:, max(j - 12, 0)]) / atr,
                          "ret15_atr": (c - W["close"][:, j - 3]) / atr,
                          "up_h90": up, "dn_h90": dn, "toclose": toc, **res})
        d = d[liqmask]
        rows.append(d)
    D = pd.concat(rows, ignore_index=True)
    # frame-only features (<= 15:00): rsi5, volumeRatio, volumeSurge, sma20, lab r/win
    fx = f[f.tod.between(1400, 1500)][["symbol", "date", "tod", "rsi5", "volumeRatio", "volumeSurge", "sma20_dist_pct", "adv20"] +
                                       [c for c in FC if c.startswith(("r_", "win_"))]]
    D = D.merge(fx, on=["symbol", "date", "tod"], how="left")
    # lab geometries -> production R
    for s in ("long", "short"):
        for g in ("t1s1", "t05s1", "t1s05"):
            ok = np.isfinite(D[f"r_{s}_{g}"].to_numpy(float))
            pr = np.full(len(D), np.nan)
            pr[ok] = prod_r(D.loc[ok, f"r_{s}_{g}"], D.loc[ok, f"win_{s}_{g}"], D.loc[ok, "close"], D.loc[ok, "atr_d"], g, tod=D.loc[ok, "tod"])
            D[f"R_{s}_{g}"] = pr
            D = D.drop(columns=[f"r_{s}_{g}", f"win_{s}_{g}"])
    # SPY & sector fromOpen at the bar
    D["spy_fo"] = [etf_fo.get(("SPY", dd), np.full(B, np.nan))[IDX[t]] for dd, t in zip(D.date, D.tod)]
    D = D.merge(p1[["symbol", "date", "sector_etf", "tradable", "earn_event", "earn_win4", "letf_or_inverse", "shortable_etb", "gap",
                    "ret_1d", "ret_5d", "prev_rvol", "or_range_atr", "split"]], on=["symbol", "date"], how="left")
    D["sec_fo"] = [etf_fo.get((e, dd), np.full(B, np.nan))[IDX[t]] if isinstance(e, str) else np.nan for e, dd, t in zip(D.sector_etf, D.date, D.tod)]
    D["rel_sec"] = D.fo - D.sec_fo; D["rel_spy"] = D.fo - D.spy_fo
    for c in D.columns:
        if D[c].dtype == np.float64:
            D[c] = D[c].astype(np.float32)
    D.to_parquet(of, index=False)
    print(m, len(D), D.date.nunique(), flush=True)
    del f, h, D, W, allb
