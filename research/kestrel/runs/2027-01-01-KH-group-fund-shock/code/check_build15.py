# Educational only — not financial advice
"""Educational only — not financial advice

KH-15 build checks (PREREG sections 9-10).  COUNTS and numerical self-checks only, no outcome statistic.

  packs   (needs the release packs again and <out>/vol): look-ahead perturbation on 12 sessions (bars starting
          after t removed / changed: every so-far fact, the tag inputs and the shock list identical; bars at or
          before t removed except the reference close: every label identical), plain-pandas recomputation of
          labels / facts / the trade form on sampled rows, stored fund grids against the raw pack.
  plan    sigma / presence / member map / shocks unchanged when LATER sessions are scrambled; E(s) unchanged when
          later sessions are removed; one month's map and a sample of shocks recomputed by separate code; SPY K = 3
          shock count against KH-03's; E(s) rows against KH-05's.
  files   structure of the written files, window assertions, matched-control recomputation, day-list overlap
          with the stored catalogue (names only), secrets scan.
Results -> <run>/build/check_build.json (merged by section).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_kh15 as B  # noqa: E402
import stage2_kh15 as S  # noqa: E402

B4, B5, K3, log = B.B4, B.B5, B.K3, B.log
RES_PATH = os.path.join(B.RUN, "build", "check_build.json")
ET = "America/New_York"


def save(section: str, res: dict) -> None:
    os.makedirs(os.path.dirname(RES_PATH), exist_ok=True)
    allr = json.load(open(RES_PATH)) if os.path.exists(RES_PATH) else {}
    allr["note"] = "Educational only — not financial advice. Build checks: counts only."
    allr[section] = res
    json.dump(allr, open(RES_PATH, "w"), indent=1, default=str)


def ndiff(a, b) -> int:
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype.kind in "fc" or b.dtype.kind in "fc":
        a, b = a.astype(float), b.astype(float)
        return int((~((a == b) | (np.isnan(a) & np.isnan(b)))).sum())
    return int((a != b).sum())


def perturb_after(arr: dict, rng, t: int) -> dict:
    """Bars starting AFTER minute t: removed for a random half of the names, changed for the rest (prices x
    0.5..1.5, volume x 0..3, 10% of the bars deleted).  check_build05.cut_and_perturb with m = t + 1."""
    m = t + 1
    a = {k: v.copy() for k, v in arr.items()}
    shape = a["close"][:, m:].shape
    f = rng.uniform(0.5, 1.5, shape)
    for k in ("open", "high", "low", "close"):
        a[k][:, m:] *= f * rng.uniform(0.98, 1.02, shape)
    hi = np.fmax(np.fmax(a["open"][:, m:], a["close"][:, m:]), np.fmax(a["high"][:, m:], a["low"][:, m:]))
    lo = np.fmin(np.fmin(a["open"][:, m:], a["close"][:, m:]), np.fmin(a["high"][:, m:], a["low"][:, m:]))
    a["high"][:, m:], a["low"][:, m:] = hi, lo
    a["volume"][:, m:] *= rng.uniform(0, 3, shape)
    kill = rng.uniform(size=shape) < 0.10
    kill |= (rng.uniform(size=shape[0]) < 0.5)[:, None]
    for k in a:
        a[k][:, m:][kill] = np.nan
    return a


def only_reference_before(arr: dict, rng, t: int) -> dict:
    """Every bar starting at or before t removed except each name's LAST one, whose open / high / low / volume
    are scrambled and whose close (the label's reference) is kept.  check_build05.before_only_reference."""
    m = t + 1
    a = {k: v.copy() for k, v in arr.items()}
    pres = ~np.isnan(a["close"][:, :m])
    last = K3.last_index(pres)[:, -1]
    rows = np.arange(len(last))
    c = np.where(last >= 0, a["close"][rows, np.maximum(last, 0)], np.nan)
    for k in a:
        a[k][:, :m] = np.nan
    ok = last >= 0
    f = rng.uniform(0.5, 1.5, ok.sum())
    a["close"][rows[ok], last[ok]] = c[ok]
    a["open"][rows[ok], last[ok]] = c[ok] * f
    a["high"][rows[ok], last[ok]] = c[ok] * np.maximum(f, 1.0) * 1.2
    a["low"][rows[ok], last[ok]] = c[ok] * np.minimum(f, 1.0) * 0.8
    a["volume"][rows[ok], last[ok]] = 1.0
    return a


def plain_minute(m: pd.DataFrame, E: pd.DataFrame, t: int, norm: pd.Series | None):
    """Separate code (long frame, pandas group-bys, no dense grid): label inputs and so-far facts at minute t for
    the names of E.  m = the pack's rows with column `mm` (bar start minute from 09:30)."""
    m = m[m.symbol.isin(set(E.symbol))]
    pre = m[m.mm <= t].sort_values(["symbol", "mm"])
    g = pre.groupby("symbol")
    ref = g.close.last()
    fwd = m[(m.mm >= t + 1) & (m.mm <= min(t + 90, 384))]
    gf = fwd.groupby("symbol")
    d = pd.DataFrame({"ref": ref}).join(pd.DataFrame({"nb": gf.size(), "hi": gf.high.max(), "lo": gf.low.min()}),
                                       how="outer")
    d = E.set_index("symbol")[["atr14", "o930", "sigma1", "norm_dvol"]].join(d, how="left")
    d["nb"] = d.nb.fillna(0)
    d["ranked"] = (d.nb >= 5) & d.ref.notna()
    d["up"] = ((d.hi - d.ref) / d.atr14).where(d.ranked)
    d["dn"] = ((d.ref - d.lo) / d.atr14).where(d.ranked)
    x = d[d.ranked].reset_index()
    top_u = set(x.sort_values(["up", "symbol"], ascending=[False, True]).symbol.head(25))
    top_d = set(x.sort_values(["dn", "symbol"], ascending=[False, True]).symbol.head(25))
    d["y"] = d.index.isin(top_u | top_d)
    d["rng_sofar"] = (g.high.max() - g.low.min()) / d.atr14
    w30 = pre[pre.mm >= t - 29].groupby("symbol")
    d["rng_30"] = (w30.high.max() - w30.low.min()) / d.atr14
    d["mv_open"] = (d.ref - d.o930).abs() / d.atr14
    ct = m[m.mm == t].set_index("symbol").close
    c1 = m[m.mm == t - 1].set_index("symbol").close
    lr = np.log(ct / c1).abs().reindex(d.index).fillna(0.0)
    d["z1"] = (lr / d.sigma1).where(d.sigma1 > 0)
    cv = g.volume.sum().reindex(d.index).fillna(0.0)
    if norm is not None:
        d["rvol_sofar"] = (cv / norm.reindex(d.index)).where(norm.reindex(d.index) > 0)
    v5 = pre[pre.mm >= t - 4].groupby("symbol").volume.sum().reindex(d.index).fillna(0.0)
    d["rvol_5"] = (v5 / (d.norm_dvol / 78.0)).where(d.norm_dvol > 0)
    tpv = ((pre.high + pre.low + pre.close) / 3.0 * pre.volume).groupby(pre.symbol).sum().reindex(d.index)
    d["vwap_dist"] = ((d.ref - tpv / cv.where(cv > 0)).abs() / d.atr14)
    return d


def plain_trade(m: pd.DataFrame, sym: str, t: int, side: int, one_r: float):
    """One name's trade form, bar by bar (gross R only)."""
    x = m[(m.symbol == sym)].set_index("mm").sort_index()
    m_e = t + 2 if t + 2 in x.index else (t + 3 if t + 3 in x.index else -1)
    if m_e < 0 or side == 0:
        return np.nan
    p_e = x.open[m_e]
    stop = p_e - side * one_r
    for mm, b in x[(x.index >= m_e) & (x.index <= t + 90)].iterrows():
        if side > 0 and b.low <= stop:
            return (min(b.open, stop) - p_e) / one_r
        if side < 0 and b.high >= stop:
            return -(max(b.open, stop) - p_e) / one_r
    w = x[(x.index >= m_e) & (x.index <= t + 90)]
    return side * (w.close.iloc[-1] - p_e) / one_r


def check_packs(out: str, n_sessions: int = 12) -> None:
    rng = np.random.default_rng(20270101)
    assets = K3.list_assets(out)
    st = pd.read_csv(os.path.join(out, "plan", "sessions.csv"))
    good = st[st.good].session.tolist()
    mn = pd.read_parquet(os.path.join(out, "plan", "minutes.parquet"))
    mem = pd.read_parquet(os.path.join(out, "plan", "members15.parquet"))
    Eall = pd.read_parquet(os.path.join(out, "plan", "E.parquet"))
    sh = pd.read_parquet(os.path.join(out, "plan", "shocks.parquet"))
    fs = pd.read_parquet(os.path.join(out, "plan", "fundstate.parquet")).set_index(["session", "fund"])
    pick = []
    for part, k in (("devfit", 2), ("devscore", 5), ("holdout", 5)):
        c = sorted(mn.session[mn.part == part].unique())
        pick += list(rng.choice(c, size=k, replace=False))
    vc = S.VolCache(out)
    R = {"sessions": sorted(pick), "minutes_checked": 0, "fact_cells_compared": 0, "fact_cells_changed": 0,
         "pr_cells_compared": 0, "pr_cells_changed": 0, "label_cells_compared": 0, "label_cells_changed": 0,
         "shock_lists_compared": 0, "shock_lists_changed": 0, "stored_rows_compared": 0, "stored_cells_changed": 0,
         "plain_label_rows": 0, "plain_label_y_mismatch": 0, "plain_ranked_mismatch": 0, "plain_fact_cells": 0,
         "plain_fact_cells_off": 0, "plain_trades": 0, "plain_trades_off": 0, "fund_grid_cells": 0,
         "fund_grid_cells_off": 0, "e_names_unranked_at_checked_minutes": 0, "e_names_at_checked_minutes": 0}
    os.makedirs(os.path.join(out, "chk"), exist_ok=True)
    for s in sorted(pick):
        day = dt.date.fromisoformat(s)
        p1m = K3.download(assets, day, os.path.join(out, "chk", f"1min-{s}.parquet"))
        syms, arr, _ = K3.load_minute_grid(p1m, day)
        raw = pd.read_parquet(p1m)
        os.remove(p1m)
        et = raw["ts"].dt.tz_convert(ET)
        assert et.dt.date.min() >= dt.date(2025, 3, 1)
        raw["mm"] = (et.dt.hour * 60 + et.dt.minute - 570).to_numpy()
        raw = raw[(raw.mm >= 0) & (raw.mm < 390)].drop_duplicates(["symbol", "ts"], keep="last")
        raw["symbol"] = raw.symbol.astype(str)
        E = Eall[Eall.session == s].reset_index(drop=True)
        i = good.index(s)
        norm = S.norm_cumvol(vc, good[i - 20:i], E.symbol.to_numpy().astype(str))
        G = S.Grid(syms, arr, E, norm)
        ms = mn[mn.session == s]
        tt = []
        for col, k in (("is_ev", 3), ("is_grid", 2)):
            c = ms.t[ms[col]].to_numpy()
            if len(c):
                tt += list(rng.choice(c, size=min(k, len(c)), replace=False))
        stored_ev = pd.read_parquet(os.path.join(out, "rows15", "ev", f"{s}.parquet")) if ms.is_ev.any() else None
        stored_gr = pd.read_parquet(os.path.join(out, "rows15", "grid", f"{s}.parquet")) if ms.is_grid.any() else None
        # --- stored fund grids against the raw pack (separate code path) ---
        z = np.load(os.path.join(out, "fund", f"{s}.npz"))
        for k, f in enumerate(z["syms"].astype(str)):
            x = raw[raw.symbol == f].set_index("mm")
            c = np.full(390, np.nan)
            c[x.index.to_numpy()] = x.close.to_numpy(float)
            R["fund_grid_cells"] += 390
            R["fund_grid_cells_off"] += ndiff(c, z["C"][k])
        for t in sorted(set(int(x) for x in tt)):
            R["minutes_checked"] += 1
            fac, lab = G.facts(t), G.labels(t)
            rk = lab["ranked"]
            R["e_names_at_checked_minutes"] += int(G.n)
            R["e_names_unranked_at_checked_minutes"] += int((~rk).sum())
            # (1) bars after t removed / changed: facts, percentiles (same ranked set), trade side identical
            G2 = S.Grid(syms, perturb_after(arr, rng, t), E, norm)
            f2 = G2.facts(t)
            for k in fac:
                R["fact_cells_compared"] += G.n
                R["fact_cells_changed"] += ndiff(fac[k], f2[k])
            for f in S.F16:
                v1 = fac[f] if f in fac else E[f].to_numpy(float)
                v2 = f2[f] if f in f2 else E[f].to_numpy(float)
                R["pr_cells_compared"] += G.n
                R["pr_cells_changed"] += ndiff(S.pct_rank_np(v1, rk), S.pct_rank_np(v2, rk))
            # (2) bars at or before t removed except the reference close: labels identical
            G3 = S.Grid(syms, only_reference_before(arr, rng, t), E, norm)
            l3 = G3.labels(t)
            for k in S.LAB_OUT:
                R["label_cells_compared"] += G.n
                R["label_cells_changed"] += ndiff(lab[k], l3[k])
            # (3) the stored rows equal a fresh computation
            for stored, cols in ((stored_ev, S.F16 + S.PR16 + ["y", "up_atr", "dn_atr"]), (stored_gr, S.PR16 + ["y"])):
                if stored is None or not (stored.t == t).any():
                    continue
                x = stored[stored.t == t].set_index("symbol")
                fr = {"symbol": G.sym}
                for f in S.F16:
                    v = fac[f] if f in fac else E[f].to_numpy(float)
                    fr[f], fr[f + "_pr"] = v, S.pct_rank_np(v, rk)
                fr.update({k: lab[k] for k in ("y", "up_atr", "dn_atr")})
                fr = pd.DataFrame(fr).set_index("symbol").reindex(x.index)
                for c in cols:
                    a, b = x[c].to_numpy(), fr[c].to_numpy()
                    if a.dtype == np.float32:
                        b = b.astype(np.float32)
                    R["stored_rows_compared"] += len(x)
                    R["stored_cells_changed"] += ndiff(a, b)
            # (4) plain-pandas recomputation
            nser = pd.Series(norm[:, t], index=G.sym)
            d = plain_minute(raw, E, t, nser).reindex(G.sym)
            R["plain_label_rows"] += G.n
            R["plain_ranked_mismatch"] += int((d.ranked.to_numpy() != rk).sum())
            R["plain_label_y_mismatch"] += int((d.y.to_numpy() != lab["y"]).sum())
            for f in B.SOFAR7:
                a, b = fac[f], d[f].to_numpy(float)
                R["plain_fact_cells"] += G.n
                with np.errstate(invalid="ignore"):
                    off = ~((np.abs(a - b) <= 1e-9 * np.maximum(1.0, np.abs(a))) | (np.isnan(a) & np.isnan(b)))
                R["plain_fact_cells_off"] += int(off.sum())
            if bool(ms.is_ev[ms.t == t].iloc[0]):
                ex = G.extras(t, lab, fac, day)
                ok = np.flatnonzero(ex["tf_valid"])
                for j in rng.choice(ok, size=min(25, len(ok)), replace=False):
                    g = plain_trade(raw, G.sym[j], t, int(ex["tf_side"][j]), float(G.one_r[j]))
                    R["plain_trades"] += 1
                    R["plain_trades_off"] += int(not abs(g - ex["tf_gross_R"][j]) <= 1e-9 * max(1.0, abs(g)))
        # (5) shocks: fund bars after t removed -> the list up to t is identical
        F = S.load_fund(out, s)
        for g, f in B.TRIG.items():
            if (s, f) not in fs.index or not bool(fs.at[(s, f), "fund_ok"]):
                continue
            sg = float(fs.at[(s, f), "sigma"])
            full = S.find_shocks15(F[f][0], F[f][1], sg)
            mine = sh[(sh.session == s) & (sh.fund == f)]
            for t, *_ in full:
                c, v = F[f][0].copy(), F[f][1].copy()
                c[t + 1:], v[t + 1:] = np.nan, np.nan
                cut = S.find_shocks15(c, v, sg)
                R["shock_lists_compared"] += 1
                R["shock_lists_changed"] += int(cut != [e for e in full if e[0] <= t])
            R["shock_lists_changed"] += int(sorted(mine.t) != [e[0] for e in full])
        log(f"check packs {s}: " + json.dumps({k: v for k, v in R.items() if k.endswith(("changed", "mismatch", "off"))}))
    R["pass"] = bool(all(R[k] == 0 for k in R if k.endswith(("changed", "mismatch", "off"))))
    R["note"] = ("percentile ranks are taken among the RANKED names (>= 5 bars in t+1..t+90, PREREG section 6), so "
                 "the ranked set is held fixed in the percentile comparison; the count of unranked E(s) names at "
                 "the checked minutes is shown")
    save("packs", R)
    log("check packs: " + json.dumps({"pass": R["pass"], "minutes": R["minutes_checked"]}))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["packs", "plan", "files"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.stage == "packs":
        check_packs(a.out)
    elif a.stage == "plan":
        import check_plan15 as C
        C.check_plan(a.out, save)
    else:
        import check_plan15 as C
        C.check_files(a.out, save)


if __name__ == "__main__":
    main()
