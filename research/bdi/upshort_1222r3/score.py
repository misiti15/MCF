"""upshort_1222r3: the hedge pair (PREREG.md). Short legs = round-1 H3 prior<=-7%, round-2 A1 ORB prior<=-7%, round-2 A3
(>= 5 pts worse than sector), all t05s1, scored with round 2's engine (lab frames, prod_r + 1.2 bp borrow). Each short
is paired with a long in its sector ETF (or SPY) bought at the same bar close; pair R = short R + hedge P/L / risk $.
The locked block 2024-11-01..2025-02-28 is never read (asserted).
    python research/bdi/upshort_1222r3/score.py extract <scratch>   -> trades, stock paths, ETF bars (scratch)
    python research/bdi/upshort_1222r3/score.py fetch <scratch>     -> 15:00-15:55 bars + fit-window daily (Alpaca GET)
    python research/bdi/upshort_1222r3/score.py score <scratch>     -> results.csv / results.json / engine_check.txt here
Educational only - not financial advice. Alpaca keys from ALPACA_API_KEY / ALPACA_SECRET_KEY (never logged)."""
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/user/MCF")
sys.path.insert(0, str(ROOT))
from mcf.research.gates import prod_r, tod_cost_mult  # noqa: E402
from research.history2y import lib  # noqa: E402

MODE, S = sys.argv[1], Path(sys.argv[2])
S.mkdir(parents=True, exist_ok=True)
LOCK = (pd.Timestamp("2024-11-01").date(), pd.Timestamp("2025-02-28").date())
FIT_MONTHS = {"2024-10", "2025-03", "2025-04", "2025-05", "2025-06", "2025-07", "2025-08", "2025-09"}
BORROW = 1.2e-4
ETFS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "SMH", "XBI", "KRE", "XHB", "XRT", "IGV"]
HEDGE = ETFS + ["SPY"]
R2 = HERE.parent / "upshort_1222r2"
MAP = pd.read_csv(R2 / "sector_map.csv")[["symbol", "sector"]]
URL = "https://data.alpaca.markets/v2/stocks/bars"
FITW = ("2023-10-02", "2024-09-30")


# ---------------------------------------------------------------------------------------------------------- extract
def x_month(m):
    U = pd.read_csv(ROOT / "data" / "universe.csv")
    etfre = re.compile(r"ETF|Trust|Fund|ProShares|Direxion|iShares|SPDR|2X|3X|Daily", re.I)
    stocks = set(U[(U.easy_to_borrow.astype(str) == "True") & ~U.name.fillna("").str.contains(etfre)].symbol)
    cols = ["symbol", "date", "tod", "close", "high", "low", "adv20", "atr_d", "fromOpen", "vwapDistPct", "rsi5",
            "dist_lod_atr", "r_short_t05s1", "win_short_t05s1"]
    d = lib.load_month(m, cols)
    assert not ((d.date >= LOCK[0]) & (d.date <= LOCK[1])).any()
    hb = d[d.symbol.isin(HEDGE)][["symbol", "date", "tod", "close", "fromOpen"]].copy()
    spy = hb[hb.symbol == "SPY"][["date", "tod", "fromOpen"]].rename(columns={"fromOpen": "spy_fo"})
    d = d[(d.adv20 >= 95e6) & (d.close >= 5) & (d.atr_d > 0) & d.symbol.isin(stocks)].reset_index(drop=True)
    d = d.merge(spy, on=["date", "tod"], how="left").merge(MAP, on="symbol", how="left")
    d = d.merge(PRIOR, on=["symbol", "date"], how="left").merge(SECP, on=["sector", "date"], how="left")
    d = d.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    key = (d.symbol.astype(str) + "|" + d.date.astype(str)).to_numpy()
    gg = d.groupby(key, sort=False)
    d["rs"] = d.fromOpen - d.spy_fo
    d["prevbar_close"] = gg.close.shift(1)
    orl = (d.close - d.dist_lod_atr * d.atr_d).where(d.tod == 950)
    d["orl"] = orl.groupby(key, sort=False).transform("max")
    base = (d.pvr >= 2) & (d.tod >= 1000) & (d.tod <= 1300) & (d.rs <= 0)
    h3 = (d.vwapDistPct < 0) & (d.rsi5 >= 60)
    masks = {"H3-7": base & (d.pret <= -7) & h3,
             "A1-ORB-7": base & (d.pret <= -7) & (d.prevbar_close >= d.orl) & (d.close < d.orl),
             "A3-5": base & (d.pret <= -4) & h3 & (d.pret - d.sec_pret <= -5)}
    r = d.r_short_t05s1.to_numpy(float)
    R = 0.25 * d.atr_d.to_numpy(float)
    c = d.close.to_numpy(float)
    ok = np.isfinite(r)
    pr = np.full(len(d), np.nan)
    pr[ok] = prod_r(r[ok], d.win_short_t05s1.to_numpy(float)[ok], c[ok], d.atr_d.to_numpy(float)[ok], "t05s1",
                    tod=d.tod.to_numpy(float)[ok])
    pr[ok] -= BORROW * c[ok] / R[ok]
    d["p"] = pr
    d["base"] = d.groupby(["date", "tod"]).p.transform("mean")   # same-minute random short (round 2's baseline)
    out = []
    for name, mk in masks.items():
        sel = mk.fillna(False).to_numpy() & ok
        x = d.loc[sel, ["symbol", "date", "tod", "sector", "close", "atr_d", "r_short_t05s1", "win_short_t05s1", "p",
                        "base"]].drop_duplicates(["symbol", "date"])
        x["leg"] = name
        out.append(x)
    t = pd.concat(out, ignore_index=True)
    t["month"] = m
    sd = set(zip(t.symbol, t.date))
    paths = d.loc[[(a, b) in sd for a, b in zip(d.symbol, d.date)], ["symbol", "date", "tod", "high", "low", "close"]]
    print(m, len(d), len(t), flush=True)
    return t, paths, hb


def daily_prior():
    dly = lib.daily().sort_values(["symbol", "date"])
    g = dly.groupby("symbol")
    dly["pret"] = (dly.close / g.close.shift(1) - 1) * 100
    dly["pvr"] = dly.volume / g.volume.transform(lambda v: v.shift(1).rolling(20, min_periods=10).mean())
    dly["nextdate"] = g.date.shift(-1)
    p = dly.dropna(subset=["nextdate"])[["symbol", "nextdate", "pret", "pvr"]].rename(columns={"nextdate": "date"})
    p["date"] = pd.to_datetime(p["date"]).dt.date
    secp = p[p.symbol.isin(ETFS)][["symbol", "date", "pret"]].rename(columns={"symbol": "sector", "pret": "sec_pret"})
    return p, secp, dly


if MODE in ("extract", "score"):
    PRIOR, SECP, DLY = daily_prior()


def extract():
    with Pool(3) as p:
        res = p.map(x_month, lib.months())
    pd.concat([a for a, _, _ in res], ignore_index=True).to_parquet(S / "r3_trades.parquet")
    pd.concat([b for _, b, _ in res], ignore_index=True).to_parquet(S / "r3_paths.parquet")
    pd.concat([c for _, _, c in res], ignore_index=True).to_parquet(S / "r3_hedgebars.parquet")


# ------------------------------------------------------------------------------------------------------------ fetch
def _get(sess, params):
    import requests
    wait = 1.0
    for _ in range(10):
        try:
            r = sess.get(URL, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(wait); wait = min(wait * 2, 60); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(wait); wait = min(wait * 2, 60); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("gave up")


def _sess():
    import requests
    s = requests.Session()
    s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    return s


def _post(args):
    date, syms = args
    sess = _sess()
    st = pd.Timestamp(f"{date} 15:00", tz="America/New_York"); en = pd.Timestamp(f"{date} 15:50", tz="America/New_York")
    rows = []
    for i in range(0, len(syms), 150):
        params = {"symbols": ",".join(syms[i:i + 150]), "timeframe": "5Min", "start": st.isoformat(), "end": en.isoformat(),
                  "feed": "sip", "adjustment": "split", "limit": 10000}
        while True:
            j = _get(sess, params)
            for s, bars in (j.get("bars") or {}).items():
                rows += [(s, date, b["t"], b["h"], b["l"], b["c"]) for b in bars]
            tok = j.get("next_page_token")
            if not tok:
                break
            params["page_token"] = tok
    return rows


def fetch():
    t = pd.read_parquet(S / "r3_trades.parquet")
    t["date"] = pd.to_datetime(t.date).dt.date
    assert not ((t.date >= LOCK[0]) & (t.date <= LOCK[1])).any()
    dates = sorted(set(pd.to_datetime(pd.read_parquet(S / "r3_hedgebars.parquet").date).dt.date))
    jobs = [(str(dt), sorted(set(t[t.date == dt].symbol) | set(HEDGE))) for dt in dates]
    out = []
    with ThreadPoolExecutor(4) as ex:
        for n, rows in enumerate(ex.map(_post, jobs)):
            out += rows
            if n % 50 == 0:
                print("post", n, len(jobs), len(out), flush=True)
    x = pd.DataFrame(out, columns=["symbol", "date", "t", "high", "low", "close"])
    ts = pd.to_datetime(x.t, utc=True).dt.tz_convert("America/New_York") + pd.Timedelta(minutes=5)
    x["tod"] = (ts.dt.hour * 100 + ts.dt.minute).astype(int)
    x.drop(columns="t").to_parquet(S / "r3_post.parquet")
    # fit-window daily bars for the betas (window ends 2024-09-30, before every scored month)
    syms = sorted(set(t.symbol) | set(HEDGE))
    sess = _sess()
    rows = []
    for i in range(0, len(syms), 100):
        params = {"symbols": ",".join(syms[i:i + 100]), "timeframe": "1Day", "start": "2023-09-25", "end": FITW[1],
                  "feed": "sip", "adjustment": "all", "limit": 10000}
        while True:
            j = _get(sess, params)
            for s, bars in (j.get("bars") or {}).items():
                rows += [(s, b["t"][:10], b["c"]) for b in bars]
            tok = j.get("next_page_token")
            if not tok:
                break
            params["page_token"] = tok
    pd.DataFrame(rows, columns=["symbol", "date", "close"]).to_parquet(S / "r3_fitdaily.parquet")
    print("done", len(x), len(rows))


# ------------------------------------------------------------------------------------------------------------ score
def betas(t):
    d = pd.read_parquet(S / "r3_fitdaily.parquet")
    d = d[d.date <= FITW[1]]
    ret = d.pivot(index="date", columns="symbol", values="close").sort_index().pct_change().loc[FITW[0]:]
    assert ret.index.max() < "2024-10-01"
    out = {}
    for s in set(t.symbol):
        for h in (t.loc[t.symbol == s, "sector"].dropna().unique().tolist() + ["SPY"]):
            if s not in ret or h not in ret or h == "unmapped":
                out[(s, h)] = 1.0
                continue
            ok = ret[s].notna() & ret[h].notna()
            out[(s, h)] = float(np.clip(np.cov(ret[s][ok], ret[h][ok])[0, 1] / ret[h][ok].var(), 0.3, 2.5)) if ok.sum() >= 120 else 1.0
    return out


def etf_cost_ps(px_in, px_out, tod):
    """$ per ETF share, LR8 basis (PREREG): entry (1c+1bp) x tod mult + 1bp cushion; market exit (1c+1bp) + max(1c, 1bp);
    sale fees at 2026 rates."""
    entry = (0.01 + 1e-4 * px_in) * tod_cost_mult(tod) + 1e-4 * px_in
    ex = (0.01 + 1e-4 * px_out) + np.maximum(0.01, 1e-4 * px_out)
    fees = 20.60e-6 * px_out + 0.000195 + 2 * 0.00005
    return entry + ex + fees


def dstat(x, col="r"):
    r = x[col].to_numpy(float)
    n = len(r)
    if n < 2:
        return dict(n=n, avg=float(r.mean()) if n else np.nan)
    day = x.groupby("date")[col].agg(["sum", "size"])
    mu = r.mean()
    se = np.sqrt(((day["sum"] - day["size"] * mu) ** 2).sum()) / n
    top = day["sum"].sort_values(ascending=False).index
    wo = x[x.date != top[0]][col]
    wo2 = x[~x.date.isin(top[:2])][col]
    cum = day["sum"].sort_index().cumsum()
    dd = float((cum.cummax().clip(lower=0) - cum).max())
    return dict(n=n, sess=int(len(day)), avg=round(mu, 4), wo_best=round(float(wo.mean()), 4),
                wo_top2=round(float(wo2.mean()), 4) if len(wo2) else np.nan, t=round(mu / se, 2) if se else np.nan,
                tot=round(float(r.sum()), 1), best_share=round(float(day["sum"].max() / r.sum()), 2) if r.sum() > 0 else None,
                maxdd=round(dd, 1))


def score():
    t = pd.read_parquet(S / "r3_trades.parquet")
    t["date"] = pd.to_datetime(t.date).dt.date
    P = pd.read_parquet(S / "r3_paths.parquet"); P["date"] = pd.to_datetime(P.date).dt.date
    Q = pd.read_parquet(S / "r3_post.parquet"); Q["date"] = pd.to_datetime(Q.date).dt.date
    HB = pd.read_parquet(S / "r3_hedgebars.parquet"); HB["date"] = pd.to_datetime(HB.date).dt.date
    for z in (t, P, Q, HB):
        assert not ((z.date >= LOCK[0]) & (z.date <= LOCK[1])).any()
    # stock paths: frame bars to 15:00 + fetched 15:05..15:55
    sp = pd.concat([P, Q[Q.tod > 1500].merge(t[["symbol", "date"]].drop_duplicates())], ignore_index=True)
    sp = sp.drop_duplicates(["symbol", "date", "tod"]).sort_values(["symbol", "date", "tod"])
    spg = {k: g for k, g in sp.groupby(["symbol", "date"])}
    hb = pd.concat([HB[["symbol", "date", "tod", "close"]], Q[(Q.tod > 1500) & Q.symbol.isin(HEDGE)][["symbol", "date", "tod", "close"]]])
    hb = hb.drop_duplicates(["symbol", "date", "tod"]).set_index(["symbol", "date", "tod"]).close.sort_index()
    # exit bar of the short leg (t05s1) - times the hedge only; the frame's R is kept
    ex_tod, agree, outc = [], [], []
    for row in t.itertuples():
        g = spg.get((row.symbol, row.date))
        R = 0.25 * row.atr_d
        tgt, stp = row.close - 0.5 * R, row.close + R
        fw = g[g.tod > row.tod] if g is not None else None
        e, o = 1555, "timed"
        if fw is not None and len(fw):
            ht = (fw.low.to_numpy() <= tgt + 1e-9); hs = (fw.high.to_numpy() >= stp - 1e-9)
            hit = np.flatnonzero(ht | hs)
            if len(hit):
                i = hit[0]
                e = int(fw.tod.iloc[i])
                o = "target" if ht[i] and (not hs[i] or row.win_short_t05s1 == 1) else "stop"
        fr = "target" if row.win_short_t05s1 == 1 else ("stop" if row.r_short_t05s1 <= -1 + 0.02 / R + 1e-6 else "timed")
        ex_tod.append(min(e, 1555)); outc.append(o); agree.append(o == fr)
    t["exit_tod"], t["sim_out"], t["agree"] = ex_tod, outc, agree
    B = betas(t)
    spyc = DLY[DLY.symbol == "SPY"].set_index(pd.to_datetime(DLY[DLY.symbol == "SPY"].date).dt.date).close
    s950 = hb.xs("SPY", level=0).xs(950, level=1)
    t["spy950c"] = t.date.map(lambda z: (spyc.get(z, np.nan) / s950.get(z, np.nan) - 1) * 100)
    t["period"] = np.where(t.month.isin(FIT_MONTHS), "fit", "check")
    t["day"] = np.select([t.spy950c > 0.3, t.spy950c < -0.3], ["up", "down"], "flat")
    t["Rps"] = 0.25 * t.atr_d
    t["lev"] = t.close / t.Rps                      # short notional per 1R of risk
    eq_pct_short = 0.125 * t.lev                    # short notional as % of equity at 1R = 0.125%
    cfgs = []
    for leg in ("H3-7", "A1-ORB-7", "A3-5"):
        for hed in ("SEC", "SPY"):
            for ratio in ("D", "B"):
                for ex in ("X", "H"):
                    cfgs.append((leg, hed, ratio, ex))
        if leg != "A3-5":
            cfgs.append((leg, "SECF", "D", "X"))
    allrows, rows = [], []
    for leg, hed, ratio, ex in cfgs:
        x = t[t.leg == leg].copy()
        if hed == "SEC":
            x = x[x.sector.notna() & (x.sector != "unmapped")]
            x["h"] = x.sector
        elif hed == "SECF":
            x["h"] = np.where(x.sector.notna() & (x.sector != "unmapped"), x.sector, "SPY")
        else:
            x["h"] = "SPY"
        x["ratio"] = [B.get((s, h), 1.0) for s, h in zip(x.symbol, x.h)] if ratio == "B" else 1.0
        etod = x.exit_tod if ex == "X" else pd.Series(1555, index=x.index)
        pin = np.array([hb.get((h, dt, tt), np.nan) for h, dt, tt in zip(x.h, x.date, x.tod)])
        pout = np.array([hb.get((h, dt, int(tt)), np.nan) for h, dt, tt in zip(x.h, x.date, etod)])
        x["hedge_gross"] = x.ratio * x.lev * (pout / pin - 1)
        notional = x.ratio * x.close * (1.0 / x.Rps)   # $ hedge per $1 of risk -> ETF shares = notional / pin
        x["hedge_cost"] = notional / pin * etf_cost_ps(pin, pout, x.tod.to_numpy(float))
        x["hedge_r"] = x.hedge_gross - x.hedge_cost
        x["r"] = x.p + x.hedge_r
        miss = int(x.r.isna().sum())
        x = x[x.r.notna()]
        x["cfg"] = f"{leg} {hed}-{ratio}-{ex}"
        allrows.append(x)
        row = {"cfg": x.cfg.iloc[0], "leg": leg, "hedge": hed, "ratio": ratio, "exit": ex, "missing_hedge_px": miss}
        for lab, y in (("all", x), ("fit", x[x.period == "fit"]), ("check", x[x.period == "check"]),
                       ("up", x[x.day == "up"]), ("flat", x[x.day == "flat"]), ("down", x[x.day == "down"])):
            row.update({f"{lab}_{k}": v for k, v in dstat(y).items()})
        dd = x.groupby("date").agg(r=("r", "sum"), spy=("spy950c", "first"))
        row["spy_corr"] = round(float(dd.r.corr(dd.spy)), 3)
        un = x.groupby("date").agg(r=("p", "sum"), spy=("spy950c", "first"))
        row["short_only_spy_corr"] = round(float(un.r.corr(un.spy)), 3)
        row["short_leg_avg"] = round(float(x.p.mean()), 4)
        row["short_leg_excess"] = round(float((x.p - x.base).mean()), 4)
        row["hedge_gross_avg"] = round(float(x.hedge_gross.mean()), 4)
        row["hedge_cost_avg"] = round(float(x.hedge_cost.mean()), 4)
        row["cost_share_of_excess"] = round(float(x.hedge_cost.mean() / (x.p - x.base).mean()), 2) if (x.p - x.base).mean() > 0 else None
        row["ratio_med"] = round(float(np.median(x.ratio)), 2)
        row["short_notional_pct_eq_med"] = round(float(np.median(eq_pct_short[x.index])), 1)
        row["pair_gross_pct_eq_med"] = round(float(np.median(eq_pct_short[x.index] * (1 + x.ratio))), 1)
        rb = (row["all_avg"] <= -0.05 and row["all_t"] <= -2) or (row["fit_avg"] < -0.03 and row["check_avg"] < -0.03)
        c1 = row["all_avg"] > 0 and row["check_avg"] > 0
        c2 = row["up_n"] >= 40 and row["up_avg"] > 0 and row["up_wo_best"] > 0
        c3 = row["all_t"] >= 2.0
        c4 = row["all_wo_best"] > 0
        c5 = abs(row["spy_corr"]) <= 0.30
        c6 = row["all_n"] >= 150
        row.update(c1=c1, c2=c2, c3=c3, c4=c4, c5=c5, c6=c6, really_bad=rb,
                   verdict="PROMISING" if all((c1, c2, c3, c4, c5, c6)) and not rb else
                   "NEAR-MISS" if c1 and c2 and not rb else "REALLY BAD" if rb else "FAIL")
        rows.append(row)
    # unhedged references (not counted)
    for leg in ("H3-7", "A1-ORB-7", "A3-5"):
        x = t[t.leg == leg].assign(r=lambda z: z.p)
        row = {"cfg": f"{leg} UNHEDGED (ref)", "leg": leg, "hedge": "none"}
        for lab, y in (("all", x), ("fit", x[x.period == "fit"]), ("check", x[x.period == "check"]),
                       ("up", x[x.day == "up"]), ("flat", x[x.day == "flat"]), ("down", x[x.day == "down"])):
            row.update({f"{lab}_{k}": v for k, v in dstat(y).items()})
        dd = x.groupby("date").agg(r=("r", "sum"), spy=("spy950c", "first"))
        row["spy_corr"] = round(float(dd.r.corr(dd.spy)), 3)
        row["short_leg_excess"] = round(float((x.p - x.base).mean()), 4)
        row["short_notional_pct_eq_med"] = round(float(np.median(eq_pct_short[x.index])), 1)
        row["verdict"] = "reference"
        rows.append(row)
    Rz = pd.DataFrame(rows)
    C = Rz[Rz.verdict != "reference"].copy()
    C["idea"] = np.where(C.hedge == "SPY", "P3-SPY ", "P2-SECTOR ") + C.leg
    fin = C.loc[C.groupby("idea").fit_avg.idxmax(), "cfg"].tolist()
    Rz["finalist"] = Rz.cfg.isin(fin)
    Rz.to_csv(HERE / "results.csv", index=False)
    A = pd.concat(allrows, ignore_index=True)
    A.to_parquet(S / "r3_pairs.parquet")
    eng = ["Educational only - not financial advice.", "engine check: re-derived t05s1 outcome (target / stop / timed) vs the frame's own label"]
    for leg, g in t.groupby("leg"):
        eng.append(f"{leg}: n {len(g)}, agree {g.agree.mean():.2%}; sim outcomes {g.sim_out.value_counts().to_dict()}")
    eng.append(f"all legs: agree {t.agree.mean():.2%} of {len(t)}")
    (HERE / "engine_check.txt").write_text("\n".join(eng) + "\n")
    (HERE / "results.json").write_text(json.dumps({
        "note": "Educational only - not financial advice. 2-year screen (lab frames, prod_r + 1.2 bp borrow short leg; ETF "
                "hedge leg LR8-basis costs), locked block never read.",
        "configs": int(len(C)), "cumulative_configs_rounds_1_3": int(len(C)) + 38,
        "sessions": {k: int(v) for k, v in t[["date", "day"]].drop_duplicates().day.value_counts().items()},
        "finalists": fin, "verdicts": C.verdict.value_counts().to_dict()}, indent=1) + "\n")
    print("\n".join(eng))
    pd.set_option("display.width", 300); pd.set_option("display.max_columns", 60)
    print(Rz[["cfg", "all_n", "all_avg", "all_wo_best", "all_wo_top2", "all_t", "all_best_share", "all_maxdd", "fit_avg",
              "check_avg", "up_n", "up_avg", "up_wo_best", "up_t", "flat_avg", "down_avg", "spy_corr", "short_leg_avg",
              "hedge_gross_avg", "hedge_cost_avg", "cost_share_of_excess", "ratio_med", "short_notional_pct_eq_med",
              "pair_gross_pct_eq_med", "verdict", "finalist"]].to_string(index=False))


if __name__ == "__main__":
    {"extract": extract, "fetch": fetch, "score": score}[MODE]()
