"""GW15 BIGDN-FALSIFY (PREREG.md): falsification checks of GW7's post-hoc EG-BIGDN lead. 2-year backtest, 1-minute bars,
GW7 / ULT-28 cost chassis imported unchanged (earngo2.py). Locked block 2024-11-01..2025-02-28 never read.
    python bigdn.py OUTDIR build   -> rows.parquet      python bigdn.py OUTDIR score -> results.json
Educational only - not financial advice."""
from __future__ import annotations

import importlib.util
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as pads

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("earngo2", HERE.parent / "earngo" / "earngo2.py")
M = importlib.util.module_from_spec(_s); sys.modules["earngo2"] = M; _s.loader.exec_module(M)
CACHE, LOCK = M.CACHE, M.LOCK

# variant: (decision hhmm, OR end hhmm exclusive, stop mode, fill mode, gap threshold)
VAR = {"BASE": (951, 950, "mid", "std", -10), "N-G8": (951, 950, "mid", "std", -8), "N-G12": (951, 950, "mid", "std", -12),
       "N-T46": (946, 946, "mid", "std", -10), "N-T56": (956, 956, "mid", "std", -10), "N-SHI": (951, 950, "hi", "std", -10),
       "S-SKIP1": (952, 950, "mid", "std", -10), "S-SSRX": (951, 950, "mid", "ssrx", -10)}


def candidates():
    ev, dl = M.events()
    ev = ev[ev.etb].copy(); ev["grp"] = "earn"
    dl["gapd"] = dl.open / dl.pclose - 1
    e = pd.read_parquet(M.EARN)
    esyms = set(e.symbol.astype(str))
    ed = e[["symbol"]].assign(d=pd.to_datetime(e["date"]).dt.normalize())
    u = pd.read_csv("/home/user/MCF/data/universe.csv")
    etb = set(u.loc[u.easy_to_borrow.astype(str).str.lower() == "true", "symbol"].astype(str))
    c = dl[(dl.gapd <= -0.09) & (dl.gapd > -0.26) & (dl.pclose >= 10) & (dl.adv_prev >= 30e6) & dl.atr_prev.notna()
           & dl.symbol.isin(etb) & dl.symbol.isin(esyms) & (dl.date >= "2024-09-16")].copy()
    c["d"] = pd.to_datetime(c.date)
    x = c[["symbol", "date", "d"]].merge(ed, on="symbol", suffixes=("", "_e"))
    near = x[(x.d_e >= x.d - pd.Timedelta(days=5)) & (x.d_e <= x.d + pd.Timedelta(days=1))]
    near_keys = set(zip(near.symbol, near.date))
    c = c[[(s, d) not in near_keys for s, d in zip(c.symbol, c.date)]]
    c = c[[(CACHE / f"{s}.parquet").exists() for s in c.symbol]]
    c = c.rename(columns={"date": "rd"}); c["grp"] = "noearn"; c["etb"] = True
    c["ssr_prev"] = c.plow <= 0.9 * c.ppclose
    # earnings keys (any reaction day) never in the non-earnings group
    ek = set(zip(ev.symbol, ev.rd))
    c = c[[(s, d) not in ek for s, d in zip(c.symbol, c.rd)]]
    cols = ["symbol", "rd", "pclose", "atr_prev", "ssr_prev", "grp"]
    M.no_locked(c.rd); M.no_locked(ev.rd)
    return pd.concat([ev[cols], c[cols]], ignore_index=True)


def job(args):
    sym, E = args
    tz = "America/New_York"
    d = pads.dataset(str(CACHE / f"{sym}.parquet"), format="parquet")
    fld = pads.field("__index_level_0__")
    L0, L1 = pd.Timestamp(LOCK[0], tz=tz), pd.Timestamp("2025-03-01", tz=tz)
    dates = sorted(E.rd)
    dmin, dmax = pd.Timestamp(dates[0], tz=tz), pd.Timestamp(dates[-1], tz=tz) + pd.Timedelta(days=1)
    b = d.to_table(filter=((fld < L0) | (fld >= L1)) & (fld >= dmin) & (fld < dmax)).to_pandas()
    if "__index_level_0__" in b.columns:
        b = b.set_index("__index_level_0__")
    b.index = pd.DatetimeIndex(b.index).tz_convert(tz); b = b.sort_index()
    M.no_locked(np.unique(b.index.date.astype(str)))
    day = b.index.date.astype(str)
    out = []
    for ev in E.itertuples():
        x = b[day == ev.rd]
        hm = (x.index.hour * 100 + x.index.minute).to_numpy()
        k = (hm >= 930) & (hm <= 1559); x, hm = x[k], hm[k]
        if len(x) < 200 or hm[0] != 930:
            continue
        O, H, L, C = (x[c].to_numpy(float) for c in ("open", "high", "low", "close"))
        if (hm < 950).sum() < 15:
            continue
        gap = (O[0] / ev.pclose - 1) * 100
        if not (3 <= abs(gap) < 25):
            continue
        ssr_cum = np.minimum.accumulate(L) <= 0.9 * ev.pclose
        atr = ev.atr_prev
        orm0 = hm < 950
        base_ok = None
        for name, (dec, ore, smode, fmode, thr) in VAR.items():
            if ev.grp == "noearn" and name != "BASE":
                continue
            if gap > thr:
                continue
            orm = hm < ore
            orh, orl = H[orm].max(), L[orm].min(); mid = (orh + orl) / 2
            j = int(np.searchsorted(hm, dec))
            if j >= len(hm):
                continue
            ssr = bool(ev.ssr_prev or ssr_cum[j - 1])
            if ssr and fmode == "open":      # post-prereg diag: SSR name filled at the bar open (no uptick premium)
                e = O[j]
            elif ssr and fmode == "low":     # post-prereg diag: SSR name filled at the bar LOW (worst price for a short)
                e = L[j]
            elif ssr:
                e = H[j:j + 3].max() if fmode == "ssrx" else H[j]
            else:
                e = O[j]
            if not e < mid:               # BASE population: fill below the OR midpoint
                continue
            stop = mid if smode == "mid" else orh
            risk = stop - e
            if risk < 0.15 * atr or risk > 1.5 * atr:
                continue
            jj = j + 2 if (ssr and fmode == "ssrx") else j   # walk from the (latest possible) fill minute
            w = M.walk(H, L, C, O, hm, jj, -1, stop)
            if w is None:
                continue
            px, kd, xt = w
            r = float(M.cost_R(np.array([-1]), np.array([hm[j]]), np.array([e]), np.array([px]), np.array([kd]),
                               np.array([risk]), np.array([1]), np.array([xt]))[0])
            rg = (e - px) / risk
            out.append(dict(cfg=name if ev.grp == "earn" else "X-NOEARN", symbol=sym, date=ev.rd, gap=gap, e=e,
                            stop=stop, px=px, kd=kd, xt=xt, r=r, r_gross=rg, ssr=ssr, risk_atr=risk / atr))
    return out


def build(W):
    c = candidates()
    print("candidates", c.groupby("grp").size().to_dict(), flush=True)
    jobs = [(s, g) for s, g in c.groupby("symbol")]
    rows = []
    with Pool(3) as p:
        for r in p.imap_unordered(job, jobs, chunksize=4):
            rows += r
    T = pd.DataFrame(rows); M.no_locked(T.date)
    T.to_parquet(W / "rows.parquet"); print(T.groupby("cfg").size().to_dict())


def live_overlap():
    sys.path.insert(0, "/home/user/MCF")
    from mcf.report.footrace import live_trades
    lt = live_trades()
    fam = lt[lt.strategy.astype(str).str.match(r"^RW[357]")]
    return fam, lt


def score(W):
    T = pd.read_parquet(W / "rows.parquet"); M.no_locked(T.date)
    sess = [s for s in M.MOD.sessions("2024-09-16", M.END) if not (LOCK[0] <= s <= LOCK[1])]
    nF = sum(1 for s in sess if M.FIT(np.array([s]))[0]); nC = len(sess) - nF

    def blk(t):
        F = M.FIT(t.date.to_numpy())
        t3 = t.assign(r=t.r_gross - 3 * (t.r_gross - t.r))
        return {"pooled": M.st(t, nF + nC), "fit": M.st(t[F], nF), "check": M.st(t[~F], nC),
                "x3_costs": M.st(t3, nF + nC), "gross_avg": round(float(t.r_gross.mean()), 4),
                "ssr_share": round(float(t.ssr.mean()), 3), "stop_share": round(float((t.kd == 1).mean()), 3)}
    res = {"note": "Educational only - not financial advice. Source: 2-year backtest (1-minute bars, ULT-28/GW7 cost chassis).",
           "sessions": {"fit": nF, "check": nC}, "configs_counted": 8, "lineage_n": 316,
           "t_bar_lineage": round(float(np.sqrt(2 * np.log(316))), 2), "configs": {}}
    for cfg, t in T.groupby("cfg"):
        res["configs"][cfg] = blk(t)
        p = res["configs"][cfg]["pooled"]
        print(cfg, p["n"], p["avg_r"], p["avg_r_wo_best_day"], p["best_day_share"], p["avg_r_wo_top2_days"], p["day_t"],
              "fit", res["configs"][cfg]["fit"].get("avg_r"), "chk", res["configs"][cfg]["check"].get("avg_r"),
              "x3", res["configs"][cfg]["x3_costs"]["avg_r"], res["configs"][cfg]["x3_costs"]["day_t"])
    B = T[T.cfg == "BASE"].copy()
    tot = B.r.sum()
    sy = B.groupby("symbol").r.agg(["sum", "count"]).sort_values("sum", ascending=False)
    top5 = sy.index[:5]
    B["month"] = B.date.str[:7]
    mo = B.groupby("month").r.agg(["sum", "count", "mean"]).round(3)
    mo3 = mo[mo["count"] >= 3]
    res["C4"] = {"base_total_r": round(float(tot), 2), "top5_symbols": {s: [round(float(sy.loc[s, "sum"]), 2), int(sy.loc[s, "count"])] for s in top5},
                 "top5_share": round(float(sy["sum"].iloc[:5].sum() / tot), 3),
                 "wo_top5_symbols": M.st(B[~B.symbol.isin(top5)], 1),
                 "n_symbols": int(len(sy)), "max_trades_one_symbol": int(sy["count"].max()),
                 "max_month_share": round(float(mo["sum"].max() / tot), 3), "max_month": mo["sum"].idxmax(),
                 "months_ge3": int(len(mo3)), "months_ge3_positive_share": round(float((mo3["sum"] > 0).mean()), 3),
                 "monthly": mo.reset_index().to_dict("records")}
    try:
        fam, lt = live_overlap()
        lt_dates = (str(lt.date.min()), str(lt.date.max()))
        fk = set(zip(fam.symbol.astype(str), fam.date.astype(str)))
        ov = {}
        for cfg in ("BASE", "X-NOEARN"):
            t = T[(T.cfg == cfg) & (T.date >= lt_dates[0]) & (T.date <= lt_dates[1])]
            hit = [(s, d) in fk for s, d in zip(t.symbol, t.date)]
            ov[cfg] = {"symbol_days_in_live_window": int(len(t)), "also_rw357_entry": int(sum(hit)),
                       "share": round(sum(hit) / len(t), 3) if len(t) else None,
                       "rw357_r_on_those": round(float(fam[[(s, d) in set(zip(t.symbol[hit], t.date[hit])) for s, d in
                                                            zip(fam.symbol.astype(str), fam.date.astype(str))]].r.sum()), 2) if any(hit) else 0.0}
        res["C2_live_overlap"] = {"live_window": lt_dates, "rw357_trades": int(len(fam)),
                                  "rw357_setups": sorted(fam.strategy.astype(str).unique().tolist()), **ov}
    except Exception as ex:  # noqa: BLE001
        res["C2_live_overlap"] = {"error": repr(ex)}
    print(json.dumps({k: v for k, v in res.items() if k in ("C4", "C2_live_overlap")}, indent=1, default=str)[:4000])
    (HERE / "results.json").write_text(json.dumps(res, indent=1, default=str))
    B.drop(columns=["month"]).to_csv(HERE / "base_trades.csv", index=False)


def diag(W):
    """POST-PREREG (written after scoring; counted +2): GW7's SSR fill (entry-minute HIGH) is the BEST price of the
    minute for a short, not a conservative one. Re-run BASE with SSR fills at the bar open and at the bar low."""
    global VAR
    VAR = {"D-FILL-OPEN": (951, 950, "mid", "open", -10), "D-FILL-LOW": (951, 950, "mid", "low", -10)}
    c = candidates(); c = c[c.grp == "earn"]
    rows = []
    with Pool(3) as p:
        for r in p.imap_unordered(job, [(s, g) for s, g in c.groupby("symbol")], chunksize=4):
            rows += r
    T = pd.DataFrame(rows); M.no_locked(T.date)
    sess = [s for s in M.MOD.sessions("2024-09-16", M.END) if not (LOCK[0] <= s <= LOCK[1])]
    nF = sum(1 for s in sess if M.FIT(np.array([s]))[0]); nC = len(sess) - nF
    out = {}
    for cfg, t in T.groupby("cfg"):
        F = M.FIT(t.date.to_numpy())
        out[cfg] = {"pooled": M.st(t, nF + nC), "fit": M.st(t[F], nF), "check": M.st(t[~F], nC),
                    "x3_costs": M.st(t.assign(r=t.r_gross - 3 * (t.r_gross - t.r)), nF + nC),
                    "gross_avg": round(float(t.r_gross.mean()), 4)}
        sy = t.groupby("symbol").r.sum().sort_values(ascending=False)
        out[cfg]["top5_share"] = round(float(sy.iloc[:5].sum() / t.r.sum()), 3) if t.r.sum() > 0 else None
        p = out[cfg]["pooled"]
        print(cfg, p["n"], p["avg_r"], p["avg_r_wo_best_day"], p["best_day_share"], p["avg_r_wo_top2_days"], p["day_t"],
              "fit", out[cfg]["fit"]["avg_r"], "chk", out[cfg]["check"]["avg_r"], out[cfg]["check"]["day_t"],
              "x3", out[cfg]["x3_costs"]["avg_r"], "top5", out[cfg]["top5_share"])
    # N-SHI expressed in BASE risk units (wider stop shrinks R per trade mechanically)
    R = pd.read_parquet(W / "rows.parquet")
    b = R[R.cfg == "BASE"].set_index(["symbol", "date"]); h = R[R.cfg == "N-SHI"].set_index(["symbol", "date"])
    j = h.join(b[["e", "stop"]], rsuffix="_b", how="inner")
    rb = j.r * (j.stop - j.e) / (j.stop_b - j.e_b)
    out["N-SHI_in_BASE_risk_units"] = {"n": int(len(j)), "avg_r": round(float(rb.mean()), 4),
                                       "BASE_same_days": round(float(b.loc[j.index].r.mean()), 4)}
    print(out["N-SHI_in_BASE_risk_units"])
    (HERE / "diag_fill.json").write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    W = Path(sys.argv[1]); W.mkdir(parents=True, exist_ok=True)
    {"build": build, "score": score, "diag": diag}[sys.argv[2]](W)
