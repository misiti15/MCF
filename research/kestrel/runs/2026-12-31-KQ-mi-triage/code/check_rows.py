#!/usr/bin/env python3
"""KQ-08: 20 panel rows recomputed by separate code.  Educational only - not financial advice.  NOTHING IS SCORED.

Separate code = long-format pandas on the re-downloaded raw 1-minute pack (no dense grid, no build_kq08 function),
the ORIGINAL code-branch feature functions (mcf/research/heat.py heat_frame, mcf/research/setup_lab.py
extra_features, research/primitives/primitives/scan.py derive) called per symbol, the trading code's ATR
(literal transcription kept in the KQ-04 builder), np.cov for beta, and mcf.costs.lot_costs for the LR8 column.
Prior-session bars come from the stored s5 reductions (the only shared input).
12 DEV rows are checked on features AND outcomes; 8 HOLDOUT rows on features only (the holdout outcome file is
not opened).  Output: per column the largest absolute difference over the rows compared; no outcome is summarised.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
from mcf.research.heat import heat_frame  # noqa: E402
from mcf.research.setup_lab import extra_features  # noqa: E402
from mcf import costs as mcosts  # noqa: E402
import kq08_load as L  # noqa: E402
import importlib.util  # noqa: E402

OUT = L.SCRATCH
_k = importlib.util.spec_from_file_location("kq04", os.path.join(os.path.dirname(os.path.dirname(HERE)),
                                                                "2026-12-30-KQ-tod-vol-norm", "code", "build_panel.py"))
kq = importlib.util.module_from_spec(_k)
_k.loader.exec_module(kq)
TESTS = [("2025-06-13", True), ("2025-12-01", True), ("2026-03-17", True), ("2026-08-14", False), ("2026-10-06", False)]
T5 = [20, 60, 120, 210, 300]


def derive(df):                                   # research/primitives/primitives/scan.py derive (3 lines, verbatim)
    df["flowFlip"] = (df["flow3"] - df["flow9prev"]).astype("float32")
    rng = (df["dist_hod_atr"] + df["dist_lod_atr"]).replace(0, np.nan)
    df["dayRangePos"] = (df["dist_lod_atr"] / rng).astype("float32")
    return df


def s5(day):
    z = np.load(os.path.join(OUT, "s5", f"{day}.npz"))
    return z, json.loads(str(z["meta"]))


def hist_frames(sym, days, di, n_sessions):
    """The symbol's 5-minute bars in its previous `n_sessions` pack sessions (valid bars only), oldest first."""
    fr = []
    j = di - 1
    while j >= 0 and len(fr) < n_sessions:
        z, m = s5(days[j])
        i = np.flatnonzero(z["syms"] == sym)
        if len(i):
            nv = 78 if m["full"] else m["n5v"]
            idx = pd.Timestamp(days[j]) + pd.Timedelta(minutes=570) + pd.to_timedelta(np.arange(nv) * 5, unit="m")
            fr.append(pd.DataFrame({n: z[k][i[0], :nv].astype(float)
                                    for k, n in (("O5", "open"), ("H5", "high"), ("L5", "low"), ("C5", "close"),
                                                 ("V5", "volume"))}, index=idx))
        j -= 1
    return fr[::-1]


def main():
    ses = pd.read_csv(os.path.join(OUT, "sessions.csv"))
    days = list(ses["session"])
    assets = kq.list_assets(OUT)
    cfg = yaml.safe_load(open(os.path.join(REPO, "config", "default.yaml")))
    model = mcosts.live_model(cfg)
    src = open("/home/user/MCF/mcf/analytics/madj.py").read()
    etf = eval(src[src.index("ETF_BETA: dict[str, float] = {") + len("ETF_BETA: dict[str, float] = "):src.index("BETA_BOUNDS")])
    rng = np.random.default_rng(20261231)
    rows_out, diffs = [], {}

    def note(col, mine, theirs):
        if (mine is None or (isinstance(mine, float) and np.isnan(mine))) and np.isnan(theirs):
            d = 0.0
        else:
            d = abs(float(mine) - float(theirs))
        e = diffs.setdefault(col, {"n": 0, "max_abs": 0.0, "max_rel": 0.0})
        e["n"] += 1
        e["max_abs"] = max(e["max_abs"], d)
        e["max_rel"] = max(e["max_rel"], d / max(abs(float(theirs)), 1e-9) if np.isfinite(theirs) else 0.0)

    for ds, with_y in TESTS:
        d = dt.date.fromisoformat(ds)
        di = days.index(ds)
        f = "panel_dev.parquet" if with_y else "panel_hold_x.parquet"
        pan = pq.read_table(os.path.join(OUT, f), filters=[("session", "=", d)]).to_pandas()
        pick = pan.iloc[np.sort(rng.choice(len(pan), 4, replace=False))]
        raw = kq.download(assets, "1min", d, OUT)
        m = pd.read_parquet(raw)
        os.remove(raw)
        et = m["ts"].dt.tz_convert("America/New_York")
        m["mm"] = et.dt.hour * 60 + et.dt.minute - 570
        m = m[(m.mm >= 0) & (m.mm < 390) & (m.low > 0)].drop_duplicates(["symbol", "ts"], keep="last")
        p = kq.download(assets, "1day", d, OUT)
        assert kq.footer_min_date(p) >= kq.FOOTER_MIN
        dly = pd.read_parquet(p)
        os.remove(p)
        dly["date"] = dly["ts"].dt.tz_convert("America/New_York").dt.date
        dly = dly[(dly.date < d) & (dly.date >= dt.date(2025, 3, 3))]
        spy = m[m.symbol == "SPY"].set_index("mm").sort_index()
        # prior 20 full sessions for the trailing checks
        kprev = [x for x in days[:di] if ses.loc[days.index(x), "full"] == 1][-20:]
        for _, r in pick.iterrows():
            sym, ti = r["symbol"], int(r["ti"])
            mt = T5[ti]
            jb = mt // 5 - 1
            b = m[m.symbol == sym].set_index("mm").sort_index()
            g = dly[dly.symbol == sym].sort_values("date").drop_duplicates("date", keep="last").tail(30)
            atr = kq.atr14_system(g)
            pcl = float(g.close.iloc[-1])
            tr = pd.concat([g.high - g.low, (g.high - g.close.shift()).abs(), (g.low - g.close.shift()).abs()], axis=1).max(axis=1)
            dv = g.close * g.volume
            sofar = b[b.index < mt]
            p0 = float(sofar[sofar.index >= mt - 5].close.iloc[-1])
            o_day = float(b.open.iloc[0])
            # filled minute grid, written independently: missing minute = flat at the previous close
            cf = b.close.reindex(range(390)).ffill().fillna(o_day)
            prevc = cf.shift().fillna(o_day)
            hf = b.high.reindex(range(390)).fillna(prevc)
            lf = b.low.reindex(range(390)).fillna(prevc)
            of = b.open.reindex(range(390)).fillna(prevc)
            vf = b.volume.reindex(range(390)).fillna(0.0)
            grp = np.arange(390) // 5
            idx = pd.Timestamp(d) + pd.Timedelta(minutes=570) + pd.to_timedelta(np.arange(78) * 5, unit="m")
            today = pd.DataFrame({"open": of.groupby(grp).first().to_numpy(), "high": hf.groupby(grp).max().to_numpy(),
                                  "low": lf.groupby(grp).min().to_numpy(), "close": cf.groupby(grp).last().to_numpy(),
                                  "volume": vf.groupby(grp).sum().to_numpy()}, index=idx).astype(np.float32).astype(float)
            c5 = today.close.to_numpy()
            mine = {"p0": p0, "atr14": atr, "prev_close": pcl, "n_bars_sofar": len(sofar), "lprice": np.log(p0),
                    "atr_pct": atr / pcl, "ladv": np.log(dv.tail(20).mean()), "prng": tr.iloc[-1] / atr,
                    "rr5": tr.tail(5).mean() / atr, "pdv": dv.iloc[-1] / dv.tail(20).mean(),
                    "dv_med20": dv.tail(20).median(), "gap_abs": abs(o_day - pcl) / atr,
                    "or20": max(b[b.index < 20].high.max() - b[b.index < 20].low.min(), 0.01) / atr,
                    "fo20": abs(c5[3] - o_day) / atr, "ret15": (c5[jb] - c5[jb - 3]) / atr,
                    "rng_sofar": (today.high.iloc[:jb + 1].max() - today.low.iloc[:jb + 1].min()) / atr,
                    "zero1_so": float((hf == lf).iloc[:mt].mean()),
                    "rv_today": float((np.log(np.concatenate([[c5[0] / o_day], c5[1:jb + 1] / c5[:jb]])) ** 2).sum())}
            # ---- family A by the ORIGINAL functions
            hist = hist_frames(sym, [dt.date.fromisoformat(x) for x in days], di, 16)
            long = pd.concat(hist + [today])
            live = pd.concat([pd.concat(hist).iloc[-60:], today])
            for frame, cols in ((live, [c for c in L.A_CONT + L.A_FLAG if c not in
                                        ("gap", "dist_pdh_atr", "dist_pdl_atr", "dist_hod_atr", "dist_lod_atr",
                                         "dist_round_atr", "dayRangePos")]),
                                (long, ["gap", "dist_pdh_atr", "dist_pdl_atr", "dist_hod_atr", "dist_lod_atr",
                                        "dist_round_atr", "dayRangePos"])):
                hfm = heat_frame(frame)
                ff = derive(hfm.join(extra_features(frame, hfm)))
                rowf = ff.loc[idx[jb]]
                for c in cols:
                    mine[c] = float(rowf[c])
                if frame is long:
                    mine["atr_d5"] = float(rowf["atr_d"])
                    full_long = ff
            # the same A features on the LONG (16-session) frame: how far the 60-bar live frame is from it
            for c in ("emaDiff", "macdPct", "heat", "rsi", "sma50_dist_pct"):
                note("longframe_vs_panel:" + c, float(full_long.loc[idx[jb], c]), float(r[c]))
            # ---- trailing facts from the prior 20 full sessions (simple loops)
            ys, xs, wr, v20, cvs, rvd = [], [], [], [], [], np.nan
            for x in kprev:
                z, mta = s5(x)
                i = np.flatnonzero(z["syms"] == sym)
                if not len(i):
                    continue
                i = i[0]
                cc = z["C5"][i].astype(float)
                sp = z["C5"][np.flatnonzero(z["syms"] == "SPY")[0]].astype(float)
                if z["m_first"][i] <= 4 and z["n_bars"][i] >= 195:
                    ys.append(np.diff(np.log(cc)))
                    xs.append(np.diff(np.log(sp)))
                rg = (z["hi60"][i, ti] - z["lo60"][i, ti]) if z["nb60"][i, ti] > 0 else 0.0
                if np.isfinite(z["p0"][i, ti]):
                    wr.append(max(rg, 0.01) / z["p0"][i, ti])
                v20.append(z["cumvol"][i, 0])
                cvs.append(z["cumvol"][i, ti])
                if x == kprev[-1] and z["m_first"][i] <= 4:
                    rvd = float((np.log(np.concatenate([[cc[0] / z["o_day"][i]], cc[1:] / cc[:-1]])) ** 2).sum())
            pr = float(etf.get(sym.upper(), 1.0))
            if len(ys) * 77 >= 150:
                yy, xx = np.concatenate(ys), np.concatenate(xs)
                beta = float(np.clip(0.5 * pr + 0.5 * np.cov(yy, xx)[0, 1] / xx.var(ddof=1), -4, 4))
            else:
                beta = pr
            mine.update(beta=beta, wr_mean20=np.mean(wr) if len(wr) >= 10 else np.nan, rv_d=rvd,
                        rvol20=float(vf.iloc[:20].sum()) / np.mean(v20) if len(v20) >= 10 else np.nan,
                        rvol_sofar=float(vf.iloc[:mt].sum()) / np.mean(cvs) if len(cvs) >= 10 else np.nan)
            if with_y:
                win = b[(b.index >= mt) & (b.index <= mt + 59)]
                ent = win[win.index <= mt + 4]
                p1 = float(ent.open.iloc[0])
                pe = float(win.close.iloc[-1])
                u = 0.25 * atr / p1
                sw = spy[(spy.index >= mt) & (spy.index <= mt + 59)]
                rs = np.log(sw.close.iloc[-1] / sw.open.iloc[0])
                lc = mcosts.lot_costs(1, p1, 100.0, [(100.0, pe, "flatten")], None, ds, model)
                cell = pan[(pan.ti == ti) & pan.r_adj_bp.notna()]
                med = float(np.median(cell.r_raw_bp.to_numpy(float) - cell.beta.to_numpy(float) * rs * 1e4))
                yv = float(np.clip(((np.log(pe / p1) - beta * rs) * 1e4 - med) / (u * 1e4), -20, 20))
                mine.update(p1=p1, m1=int(ent.index[0]), r_raw_bp=np.log(pe / p1) * 1e4, r_spy_bp=rs * 1e4,
                            r_adj_bp=(np.log(pe / p1) - beta * rs) * 1e4, r_raw_R=np.log(pe / p1) / u,
                            rng60_bp=(win.high.max() - win.low.min()) / p1 * 1e4, n_bars_60=len(win),
                            fut30=np.log(win[win.index <= mt + 29].close.iloc[-1] / p1) / u, one_r_bp=u * 1e4,
                            cost_lr8_r=(lc["entry"] + lc["market"]) / 100.0 / (0.25 * atr),
                            cost_strict_r=(2 * (0.01 + 1e-4 * p1) + 1.4e-4 * p1) / (0.25 * atr),
                            cost_quote_r=(21e-4 if ti == 0 else 12e-4) * p1 / (0.25 * atr), y=yv,
                            side=float(np.sign(yv)))
                note("lr8_fees_r (not in cost_lr8_r)", (lc["sec"] + lc["taf"] + lc["cat"]) / 100.0 / (0.25 * atr), 0.0)
            for c, v in mine.items():
                note(c, v, float(r[c]))
            rows_out.append({"session": ds, "symbol": sym, "m_t": mt, "with_outcomes": with_y})
    res = {"rows": rows_out, "n_rows": len(rows_out), "columns_checked": len([c for c in diffs if ":" not in c and "(" not in c]),
           "diffs": diffs}
    json.dump(res, open(os.path.join(os.path.dirname(HERE), "build", "check_rows.json"), "w"), indent=1)
    for c, e in diffs.items():
        print(f"{c:36s} n={e['n']:2d} max_abs={e['max_abs']:.3g} max_rel={e['max_rel']:.3g}")


if __name__ == "__main__":
    main()
