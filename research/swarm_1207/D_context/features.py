"""Lane D (market context / cross-asset) feature build on the harness panels. Point-in-time only.
Educational only - not financial advice. Research only.
Adds to each snapshot row (symbol, date, tod) the same-time state of index / sector / cross-asset ETFs
(r_open_atr, r_pc_pct, vwap_atr, rng_atr of SPY QQQ IWM SMH SOXL XLK..XLC TLT GLD XLE XOP), cross-sectional
dispersion, the stock's sector-ETF reading (sector map from ANOTHER window's daily returns: T3 uses the T2 map,
T2 / X use the T3 map; names missing there use their own window - flagged), 60-day beta to SPY known at the open
(daily returns through yesterday), SPY daily-close context through yesterday (ret, ATR %, 20-day high / low,
5-day return) and calendar flags (weekday, turn of month, opex / triple witching, holiday-adjacent)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
import swarmlib as S  # noqa: E402

TODS = [1000, 1100, 1300, 1500]
SECT = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "SMH"]
CTX_ETF = ["SPY", "QQQ", "IWM", "SMH", "SOXL", "TLT", "GLD", "XLE", "XOP"] + [s for s in SECT if s not in ("SMH", "XLE")]
ETFS = set("SPY QQQ IWM DIA SMH SOXX SOXL TQQQ SQQQ SPXL XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC TLT IEF USO GLD "
           "SLV UUP HYG KRE XBI XRT ITB VXX UVXY XOP GDX ARKK EEM FXI".split())
IDX = {"SPY", "QQQ", "IWM"}


def sector_map(win):
    d = S.load_daily(win, cols=["symbol", "date", "ret_pct"])
    w = d.pivot_table(index="date", columns="symbol", values="ret_pct")
    sec = [s for s in SECT if s in w]
    c = w.corrwith if False else None
    cm = pd.DataFrame({s: w.corrwith(w[s]) for s in sec})
    # SMH only when clearly semis (corr to SMH beats XLK by > 0.03)
    best = cm.drop(columns=["SMH"]).idxmax(axis=1)
    semi = (cm["SMH"] - cm["XLK"]) > 0.03
    best[semi] = "SMH"
    best = best[cm.max(axis=1) >= 0.3]
    return best.drop(labels=[s for s in best.index if s in ETFS], errors="ignore")


def maps():
    m3, m2, mx = sector_map("T3"), sector_map("T2"), sector_map("X")
    out = {}
    out["T3"] = pd.concat([m2, m3[~m3.index.isin(m2.index)]]), set(m3.index) - set(m2.index)
    out["T2"] = pd.concat([m3, m2[~m2.index.isin(m3.index)]]), set(m2.index) - set(m3.index)
    out["X"] = pd.concat([m3, m2[~m2.index.isin(m3.index)], mx[~mx.index.isin(m3.index) & ~mx.index.isin(m2.index)]]), \
        set(mx.index) - set(m3.index) - set(m2.index)
    return out


def calendar(dates):
    d = pd.DatetimeIndex(sorted(set(pd.to_datetime(dates))))
    cal = pd.DataFrame(index=d)
    cal["dow"] = d.dayofweek
    ym = d.to_period("M")
    cal["tom_rank"] = pd.Series(range(len(d)), index=d).groupby(ym).rank().to_numpy()      # 1 = first session
    cal["tom_rrank"] = pd.Series(range(len(d)), index=d).groupby(ym).rank(ascending=False).to_numpy()
    # third Friday (opex); if holiday, Thursday before
    fri = [(x.year, x.month) for x in d]
    opex = set()
    for y, m in sorted(set(fri)):
        f = pd.Timestamp(y, m, 1)
        f = f + pd.Timedelta(days=int((4 - f.dayofweek) % 7 + 14))
        opex.add(f if f in d else f - pd.Timedelta(days=1))
    cal["opex"] = [x in opex for x in d]
    cal["triple"] = cal.opex & d.month.isin([3, 6, 9, 12])
    opw = set()
    for f in opex:
        for k in range(0, 5):
            opw.add(f - pd.Timedelta(days=int(k)))
    cal["opex_week"] = [x in opw for x in d]
    cal["post_opex_mon"] = [(x.dayofweek == 0) and ((x - pd.Timedelta(days=3)) in opex) for x in d]
    # holidays: a weekday with no session inside the calendar span, only where the span is contiguous (gap <= 4 days)
    bd = pd.bdate_range(d.min(), d.max())
    miss = [x for x in bd if x not in d]
    nxt = pd.Series(d[1:].tolist() + [pd.NaT], index=d)
    prv = pd.Series([pd.NaT] + d[:-1].tolist(), index=d)
    cal["pre_hol"] = [(pd.notna(nxt[x]) and (nxt[x] - x).days <= 5 and any(x < m < nxt[x] for m in miss)) for x in d]
    cal["post_hol"] = [(pd.notna(prv[x]) and (x - prv[x]).days <= 5 and any(prv[x] < m < x for m in miss)) for x in d]
    cal.index = cal.index.strftime("%Y-%m-%d") if isinstance(dates.iloc[0], str) else cal.index
    return cal


def spy_daily(win):
    d = S.load_daily(win)
    s = d[d.symbol.astype(str) == "SPY"].sort_values("date")
    c = pd.DataFrame({"date": s.date.to_numpy()})
    for k in ["ret_pct", "atr_pct", "hi20_atr", "lo20_atr", "r5_pct", "r20_pct", "streak", "range_atr", "clpos"]:
        c["spyd_" + k] = s[k].to_numpy()
    # lagged copies (known at the next open)
    lag = c.copy()
    lag.columns = ["date"] + ["spyp_" + k[5:] for k in c.columns[1:]]
    lag["date"] = lag["date"].shift(-1)
    lag = lag.dropna(subset=["date"])
    # beta 60d to SPY known at the open: daily returns through yesterday
    w = d.pivot_table(index="date", columns="symbol", values="ret_pct").sort_index()
    sp = w["SPY"]
    cov = w.rolling(60, min_periods=40).cov(sp)
    var = sp.rolling(60, min_periods=40).var()
    beta = cov.div(var, axis=0).shift(1)
    beta = beta.stack().rename("beta60").reset_index()
    return c, lag, beta, d


def build(win, mp, tod, sd):
    smap, own = mp[win]
    P = S.load_snap(win, tods=[tod])
    P["symbol"] = P.symbol.astype(str)
    key = ["date", "tod"]
    e = P[P.symbol.isin(CTX_ETF)][["symbol"] + key + ["r_open_atr", "r_pc_pct", "vwap_atr", "rng_atr", "gap_pct"]]
    ctx = e.pivot_table(index=key, columns="symbol", values=["r_open_atr", "r_pc_pct", "vwap_atr", "rng_atr", "gap_pct"])
    ctx.columns = [f"x_{s}_{v}" for v, s in ctx.columns]
    ctx = ctx.reset_index()
    stk = P[~P.symbol.isin(ETFS) & S.default_universe(P)]
    disp = stk.groupby(key).r_open_atr.agg(disp="std").reset_index()
    P = P.merge(ctx, on=key, how="left").merge(disp, on=key, how="left")
    # sector reading
    P["sector"] = P.symbol.map(smap)
    P["sector_own"] = P.symbol.isin(own)
    sec = e[e.symbol.isin(SECT)][["symbol"] + key + ["r_open_atr", "r_pc_pct"]].rename(
        columns={"symbol": "sector", "r_open_atr": "sec_r_open_atr", "r_pc_pct": "sec_r_pc_pct"})
    P = P.merge(sec, on=["sector"] + key, how="left")
    c, lag, beta, d = sd
    P = P.merge(lag, on="date", how="left").merge(beta, on=["date", "symbol"], how="left")
    cal = calendar(P.date)
    cal.index.name = "date"
    P = P.merge(cal.reset_index(), on="date", how="left")
    for k in P.columns:
        if P[k].dtype == np.float64:
            P[k] = P[k].astype(np.float32)
    return P


def build_daily(win, mp, sd):
    smap, own = mp[win]
    c, lag, beta, d = sd
    d = d.copy()
    d["symbol"] = d.symbol.astype(str)
    d = d.merge(c, on="date", how="left")
    cal = calendar(d.date)
    cal.index.name = "date"
    cal = cal.reset_index()
    # next-session calendar flags (the d1 target day) - known at today's close (calendar is public)
    nx = cal.copy()
    nx.columns = ["date"] + ["next_" + k for k in cal.columns[1:]]
    nx["date"] = nx["date"].shift(1)
    d = d.merge(cal, on="date", how="left").merge(nx.dropna(subset=["date"]), on="date", how="left")
    stk = d[~d.symbol.isin(ETFS) & S.default_universe(d)]
    disp = stk.groupby("date").ret_atr.agg(ddisp="std").reset_index()
    d = d.merge(disp, on="date", how="left")
    return d


if __name__ == "__main__":
    out = S.SCR / "D_context"
    mp = maps()
    import gc
    for w in ["T3", "T2", "X"]:
        sd = spy_daily(w)
        D = build_daily(w, mp, sd)
        D.to_parquet(out / f"ddaily_{w}.parquet", compression="zstd")
        del D
        for tod in TODS:
            P = build(w, mp, tod, sd)
            P.to_parquet(out / f"dsnap_{w}_{tod}.parquet", compression="zstd")
            print(w, tod, len(P), P.sector.notna().mean().round(3), P.sector_own.mean().round(3), P.beta60.notna().mean().round(3), flush=True)
            del P; gc.collect()
        del sd; gc.collect()
    for w in ["T3", "T2", "X"]:
        sm, own = mp[w]
        print(w, sm.value_counts().to_dict())
