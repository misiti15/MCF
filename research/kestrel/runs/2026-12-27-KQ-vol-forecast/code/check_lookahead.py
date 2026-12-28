#!/usr/bin/env python3
"""KQ-01 builder unit check: no look-ahead.  Educational only - not financial advice.

Picks N random elig = 1 rows of panel_dev.parquet (seeded), re-downloads the raw packs they depend on (the
session's 1min pack, the 1min packs of the previous 20 K-sessions, the 1day pack the builder used) and
recomputes EVERY panel column with separate, slow, explicit code (plain Python loops per minute, pandas for the
daily part).  Features are computed from a bar table that is physically truncated to m <= m_t - 1 before any
arithmetic; targets only from bars with m >= m_t.

Second test (perturbation): the builder's own reduce_minutes() is run on the session pack twice - as is, and
with every bar at m >= m_t multiplied by 3.  All feature columns of that tau must be bit-identical; the
targets must change.

Only DEV sessions are touched (the holdout file is never opened).  Raw packs are deleted afterwards.

Usage: check_lookahead.py --out /home/user/kq01-scratch [--n 3] [--seed 20261228]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_panel as bp  # noqa: E402  (only: asset listing, download, locked-block assert, reduce_minutes)

TAU_M = dict(bp.TAUS)


def load_sym(path: str, symbol: str, day: dt.date) -> pd.DataFrame:
    """Bars of one symbol, with m = minutes from 09:30 ET (bar start)."""
    b = pd.read_parquet(path, filters=[("symbol", "=", symbol)])
    et = b["ts"].dt.tz_convert("America/New_York")
    assert (et.dt.date == day).all()
    b = b.assign(m=(et.dt.hour * 60 + et.dt.minute - 570).to_numpy())
    b = b[(b.m >= 0) & (b.m < 390)].drop_duplicates("m", keep="last").sort_values("m")
    return b[["m", "open", "high", "low", "close"]].reset_index(drop=True)


def filled(b: pd.DataFrame, upto: int) -> list[tuple[float, float, float, float]]:
    """Filled 1-min grid for minutes 0..upto-1 from the bars in `b` (which the caller has already truncated)."""
    by_m = {int(r.m): (r.open, r.high, r.low, r.close) for r in b.itertuples()}
    first_open = b.iloc[0].open
    out, prev_close, seen = [], None, False
    for m in range(upto):
        if m in by_m:
            out.append(by_m[m]); prev_close = by_m[m][3]; seen = True
        elif not seen:
            out.append((first_open,) * 4)
        else:
            out.append((prev_close,) * 4)
    return out


def five(g1):
    return [(g1[k][0], max(x[1] for x in g1[k:k + 5]), min(x[2] for x in g1[k:k + 5]), g1[k + 4][3])
            for k in range(0, len(g1) - len(g1) % 5, 5)]


def terms(o, h, l, c):
    hl, cc, u, d = math.log(h / l), math.log(c / o), math.log(h / o), math.log(l / o)
    return hl * hl / (4 * math.log(2)), 0.5 * hl * hl - (2 * math.log(2) - 1) * cc * cc, u * (u - cc) + d * (d - cc)


def rv5(g1):
    f = five(g1)
    tot, prev = 0.0, None
    for (o, h, l, c) in f:
        r = math.log(c / o) if prev is None else math.log(c / prev)
        tot += r * r
        prev = c
    return tot


def p0_of(b, mt):
    w = b[(b.m >= mt - 5) & (b.m <= mt - 1)]
    return float(w.iloc[-1].close) if len(w) else float("nan")


def rng_of(b, a, z):
    w = b[(b.m >= a) & (b.m <= min(z, 389))]
    if not len(w):
        return float("nan"), float("nan"), 0
    return float(w.high.max()), float(w.low.min()), len(w)


def recompute(symbol, day, tau, out, assets, K, daily_source) -> dict:
    mt = TAU_M[tau]
    bp.assert_unlocked(day)
    raw = bp.download(assets, "1min", day, out)
    allb = load_sym(raw, symbol, day)
    os.remove(raw)
    feat = allb[allb.m <= mt - 1].copy()          # <- the ONLY bars any feature may see
    tgt = allb[allb.m >= mt].copy()               # <- the ONLY bars the target may see
    r = {}
    r["m_first"] = int(feat.m.min())
    r["n_bars_sofar"] = len(feat)
    r["m_last"] = int(feat.m.max())
    p0 = p0_of(feat, mt)
    r["p0"] = p0
    hi, lo, nb = rng_of(tgt, mt, mt + 59)
    r["n_bars_60"], r["hi60"], r["lo60"] = nb, hi, lo
    rg = hi - lo if nb else 0.0
    r["y_range"] = max(rg, 0.01) / p0
    r["y_floor"] = int(rg < 0.01)
    r["y_env"] = max(max(hi, p0) - min(lo, p0), 0.01) / p0 if nb else 0.01 / p0
    r["y_exc"] = max(hi - p0, p0 - lo, 0.01) / p0 if nb else 0.01 / p0
    for nm, z in (("y_range120", mt + 119), ("y_rangeclose", 389)):
        h2, l2, n2 = rng_of(tgt, mt, z)
        r[nm] = max(h2 - l2 if n2 else 0.0, 0.01) / p0
    ho, lo_, no = rng_of(feat, 0, 19)
    r["or20"] = max(ho - lo_, 0.01) / p0
    g1 = filled(feat, mt)
    g5 = five(g1)
    for bar, g, step in (("1m", g1, 1), ("5m", g5, 5)):
        t = [terms(*x) for x in g]
        for w, lo_m in (("w30", max(0, mt - 30)), ("w60", max(0, mt - 60)), ("so", 0)):
            seg = t[lo_m // step: mt // step]
            for i, e in enumerate(("pk", "gk", "rs")):
                r[f"v_{e}_{bar}_{w}"] = sum(x[i] for x in seg) / len(seg)
    r["zero1_so"] = sum(1 for x in g1 if x[1] == x[2]) / len(g1)
    r["rv_today"] = rv5(g1)
    # ---- daily part: pandas, with the trading code's ATR transcription
    if daily_source == "own":
        dpath = bp.download(assets, "1day", day, out)
    else:
        dday = dt.date.fromisoformat(daily_source.split("1day-")[1])
        dpath = bp.download(assets, "1day", dday, out)
    assert bp.footer_min_date(dpath) >= bp.FOOTER_MIN
    dd = pd.read_parquet(dpath, filters=[("symbol", "=", symbol)])
    os.remove(dpath)
    dd["date"] = dd["ts"].dt.tz_convert("America/New_York").dt.date
    g = dd[(dd["date"] < day) & (dd["date"] >= bp.FIRST_DAY)].sort_values("date").tail(30).reset_index(drop=True)
    assert g["date"].max() < day
    r["n_daily"] = len(g)
    r["prev_close"] = float(g.close.iloc[-1])
    r["atr14"] = bp.atr14_system(g)               # literal mcf/features.py atr()
    r["dv_med20"] = float((g.close * g.volume).tail(20).median())
    r["atr_pct_prev"] = r["atr14"] / r["prev_close"]
    r["x_b0"] = r["atr14"] / p0
    r["adj_ok"] = int(abs(math.log(p0 / r["prev_close"])) <= math.log(3))
    for n in (10, 20):
        x = g.tail(n + 1).reset_index(drop=True)
        j = np.log(x.open[1:].to_numpy() / x.close[:-1].to_numpy())
        y = x.iloc[1:]
        c, u, d = np.log(y.close / y.open), np.log(y.high / y.open), np.log(y.low / y.open)
        k = 0.34 / (1.34 + (n + 1) / (n - 1))
        rth = k * c.var(ddof=1) + (1 - k) * float((u * (u - c) + d * (d - c)).mean())
        r[f"v_yz_d{n}"] = float(pd.Series(j).var(ddof=1)) + rth
        r[f"v_yzrth_d{n}"] = rth
    # ---- trailing part: the previous 20 K-sessions, each from its own re-downloaded pack
    pos = K.index(day)
    wr, rv = [], []
    for s in K[max(0, pos - 20):pos]:
        assert s < day
        raw = bp.download(assets, "1min", s, out)
        b = load_sym(raw, symbol, s)
        os.remove(raw)
        valid = len(b) >= 195 and int(b.m.min()) <= 4
        p0s = p0_of(b, mt) if len(b) else float("nan")
        if valid and p0s == p0s:
            h_, l_, n_ = rng_of(b, mt, mt + 59)
            wr.append(max(h_ - l_ if n_ else 0.0, 0.01) / p0s)
        else:
            wr.append(float("nan"))
        rv.append(rv5(filled(b, 390)) if valid else float("nan"))
    wr, rv = np.array(wr), np.array(rv)
    r["wr_prev"], r["wr_mean20"], r["wr_n20"] = wr[-1], np.nanmean(wr), int(np.isfinite(wr).sum())
    r["rv_d"], r["rv_w"], r["rv_w_n"] = rv[-1], np.nanmean(rv[-5:]), int(np.isfinite(rv[-5:]).sum())
    r["rv_m"], r["rv_m_n"] = np.nanmean(rv), int(np.isfinite(rv).sum())
    return r


def perturb_test(day, tau, out, assets) -> dict:
    """Builder code on the real pack vs the pack with every bar at m >= m_t multiplied by 3."""
    mt = TAU_M[tau]
    raw = bp.download(assets, "1min", day, out)
    syms, O, H, L, C, _ = bp.load_minute_grid(raw, day)
    os.remove(raw)
    a, sa, _ = bp.reduce_minutes(syms, O, H, L, C)
    O2, H2, L2, C2 = (X.copy() for X in (O, H, L, C))
    for X in (O2, H2, L2, C2):
        X[:, mt:] *= 3.0
    b, sb, _ = bp.reduce_minutes(syms, O2, H2, L2, C2)
    a, b = a[a.tau == tau].reset_index(drop=True), b[b.tau == tau].reset_index(drop=True)
    tg = set(bp.TGT_COLS)
    feat_cols = [c for c in a.columns if c not in tg]
    same = all(a[c].equals(b[c]) for c in feat_cols)
    changed = float((a["y_range"] != b["y_range"]).mean())
    return {"session": str(day), "tau": tau, "rows": int(len(a)), "feature_cols_checked": len(feat_cols),
            "features_bit_identical": bool(same), "share_rows_target_changed": changed}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--seed", type=int, default=20261228)
    a = ap.parse_args()
    assets = bp.list_assets(a.out)
    sess = pd.read_csv(os.path.join(a.out, "sessions.csv"))
    K = [dt.date.fromisoformat(x) for x in sess[sess.full == 1].session]
    src = dict(zip(sess.session, sess.daily_source))
    keys = pd.read_parquet(os.path.join(a.out, "panel_dev.parquet"), columns=["symbol", "session", "tau", "elig"])
    el = keys[keys.elig == 1]
    pick = el.sample(a.n, random_state=a.seed)
    report = {"seed": a.seed, "rows": [], "perturbation": []}
    cols = [c for c in bp.PANEL_COLS if c not in ("symbol", "session", "tau", "m_t", "k_idx", "block", "purge",
                                                  "tier", "elig_static", "elig")]
    worst_all = 0.0
    for p in pick.itertuples():
        day = dt.date.fromisoformat(p.session)
        row = pd.read_parquet(os.path.join(a.out, "panel_dev.parquet"),
                              filters=[("session", "=", p.session), ("symbol", "=", p.symbol), ("tau", "=", p.tau)])
        assert len(row) == 1
        row = row.iloc[0]
        r = recompute(p.symbol, day, p.tau, a.out, assets, K, src[p.session])
        diffs = {}
        for c in cols:
            x, y = float(row[c]), float(r[c])
            diffs[c] = 0.0 if (x == y or (x != x and y != y)) else abs(x - y) / max(abs(y), 1e-300)
        worst = max(diffs, key=diffs.get)
        worst_all = max(worst_all, diffs[worst])
        report["rows"].append({"symbol": p.symbol, "session": p.session, "tau": p.tau, "cols_compared": len(cols),
                               "max_rel_diff": diffs[worst], "worst_col": worst,
                               "panel": {c: float(row[c]) for c in ("p0", "y_range", "x_b0", "v_pk_1m_w30",
                                                                     "v_rs_5m_so", "wr_mean20", "rv_m", "v_yz_d20")},
                               "recomputed": {c: float(r[c]) for c in ("p0", "y_range", "x_b0", "v_pk_1m_w30",
                                                                         "v_rs_5m_so", "wr_mean20", "rv_m",
                                                                         "v_yz_d20")}})
        report["perturbation"].append(perturb_test(day, p.tau, a.out, assets))
        print(json.dumps(report["rows"][-1]), flush=True)
        print(json.dumps(report["perturbation"][-1]), flush=True)
    report["max_rel_diff_all"] = worst_all
    report["pass"] = bool(worst_all < 2e-5 and all(x["features_bit_identical"] and x["share_rows_target_changed"] > 0.9
                                                   for x in report["perturbation"]))
    json.dump(report, open(os.path.join(a.out, "meta", "lookahead_check.json"), "w"), indent=1)
    print("PASS" if report["pass"] else "FAIL", worst_all)


if __name__ == "__main__":
    main()
