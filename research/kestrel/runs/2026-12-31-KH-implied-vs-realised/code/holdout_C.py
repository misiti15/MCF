#!/usr/bin/env python3
"""KH-09 lane C (TRADE) — frozen scoring script.  Educational only — not financial advice.

A MEASUREMENT (MCF trades stock, not options).  Prints every number PREREG.md section 5 registers for lane C:
C1, C5 (gated), C2, C3, C4, C6, C7, K1 (descriptive), the before-cost and tight lines, the matched-control levels,
the MDE line and the bar-tier split of C1 / C5 (rule T4).  No free parameter: every rule is read from
results/frozen_C.json (written from PREREG text before the DEV scores were read; nothing in it was fitted).

Source label of every number: bar study (2-year history bars + Live session bars + Alpaca option bars); engine
"KH-09 option-bar straddle event study with the options_1206 cost model" (12-04 spread snapshot x 1.5 + $0.05 a
contract a side; bars treated as mid).  Not Live trades, not a 2-year backtest, not Shadow, not Session replay.

Usage (the holdout agent runs the first line ONCE, after the freeze commit):
    python holdout_C.py --block holdout --data /home/user/kh09-scratch --out <run>/holdout
    python holdout_C.py --block dev     --data /home/user/kh09-scratch --out <run>/results     # analyst's DEV test
The script opens only the files of the chosen block (trades09_<b>, controls09_<b>, opt09_<b>, universe09_<b>,
outcomes09_<b>); `dev` keeps dev_part == "score" (175 sessions).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = os.path.join(HERE, "..", "results", "frozen_C.json")
LOCK = ("2024-11-01", "2025-02-28")
N_CONFIG = {"registered": 0, "post-hoc": 0}
ROWS: list[dict] = []


# ---------------------------------------------------------------------------------------------- statistics
def day_t(x) -> float:                                   # same formula as mcf/analytics/robust.py day_t
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L: int = 5) -> float:                        # carry t: Newey-West, 5 session lags (Bartlett)
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    e = x - x.mean()
    v = float(e @ e) / n
    for k in range(1, min(L, n - 1) + 1):
        v += 2.0 * (1.0 - k / (L + 1.0)) * float(e[k:] @ e[:-k]) / n
    return 0.0 if not v > 0 else float(x.mean() / math.sqrt(v / n))


def stats(per_trade: pd.DataFrame, col: str, row: str, kind: str, note: str = "", count: bool = True) -> dict:
    """per_trade: one row per trade (or per flagged name for a difference) with `session` and `col`.
    mean = mean over sessions of the per-session mean (PREREG section 5 / 6)."""
    d = per_trade[np.isfinite(per_trade[col].to_numpy(float))]
    g = d.groupby("session")[col].mean().sort_index()
    s = g.to_numpy(float)
    o = np.sort(s)[::-1]
    tot = float(s.sum())
    r = {"row": row, "kind": kind, "n": int(len(d)), "sessions": int(len(s)),
         "mean": float(s.mean()) if len(s) else np.nan,
         "wo_best_day": float(o[1:].mean()) if len(o) > 1 else np.nan,
         "wo_top2_days": float(o[2:].mean()) if len(o) > 2 else np.nan,
         "best_day_share": float(o[0] / tot) if len(o) and tot > 0 else np.nan,
         "day_t": day_t(s), "carry_t": nw_t(s),
         "worst_day": float(o[-1]) if len(o) else np.nan,
         "green_days": float((s > 0).mean()) if len(s) else np.nan,
         "pooled_mean": float(d[col].mean()) if len(d) else np.nan,
         "pooled_median": float(d[col].median()) if len(d) else np.nan,
         "win_share": float((d[col] > 0).mean()) if len(d) else np.nan, "note": note}
    if count:
        N_CONFIG[kind] = N_CONFIG.get(kind, 0) + 1
    ROWS.append(r)
    return r


# ---------------------------------------------------------------------------------------------- matching
def rebuild_trade_controls(t: pd.DataFrame, fz: dict) -> pd.DataFrame:
    """Independent rebuild of the 'trade' matcher (PREREG section 4 inside the tradable set; BUILD deviation 6):
    pool and events = completed lists A-C trades with a valid 09:50 straddle; same session, D bucket and im_atr
    tercile; the 3 nearest by |ln IM difference| (ties A-Z); flagged event vs unflagged (rank > 100) pool."""
    k = int(fz["control"]["k"])
    d = t[t.x_ok & t.abc & t.optv & (t.IM > 0)].copy()
    d["lnIM"] = np.log(d.IM)
    out = []
    for _, g in d.groupby(fz["control"]["cell"], sort=False):
        ev, pool = g[g.flag], g[g.unflag].sort_values("symbol")
        if not len(ev) or not len(pool):
            continue
        ps, pv = pool.symbol.to_numpy(), pool.lnIM.to_numpy()
        for e in ev.itertuples(index=False):
            dist = np.abs(pv - e.lnIM)
            for r, j in enumerate(np.argsort(dist, kind="stable")[:k]):
                out.append((e.session, e.symbol, r + 1, ps[j], float(dist[j])))
    return pd.DataFrame(out, columns=["session", "symbol", "ctrl_rank", "ctrl_symbol", "dist"])


def diff_frame(ev: pd.DataFrame, ctr: pd.DataFrame, t: pd.DataFrame, col: str) -> pd.DataFrame:
    """Per flagged trade: its value, the mean of its controls' values, the difference."""
    c = ctr.merge(t[["session", "symbol", col]].rename(columns={"symbol": "ctrl_symbol", col: "cv"}),
                  on=["session", "ctrl_symbol"], how="left")
    c = c[np.isfinite(c.cv.to_numpy(float))]
    cm = c.groupby(["session", "symbol"]).cv.mean().rename("ctrl").reset_index()
    d = ev[["session", "symbol", "tier", col]].merge(cm, on=["session", "symbol"], how="inner")
    d = d[np.isfinite(d[col].to_numpy(float))]
    d["diff"] = d[col] - d["ctrl"]
    return d


def min_names(d: pd.DataFrame, k: int) -> tuple[pd.DataFrame, int]:
    n = d.groupby("session").symbol.transform("size")
    return d[n >= k], int((d.groupby("session").size() < k).sum())


# ---------------------------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--block", required=True, choices=["dev", "holdout"])
    ap.add_argument("--data", default="/home/user/kh09-scratch")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    fz = json.load(open(FROZEN))
    out = a.out or os.path.join(HERE, "..", "results" if a.block == "dev" else "holdout")
    os.makedirs(out, exist_ok=True)
    rd = lambda stem, cols=None: pd.read_parquet(os.path.join(a.data, f"{stem}_{a.block}.parquet"), columns=cols)  # noqa: E731

    t = rd("trades09")
    ctr_file = rd("controls09")
    o = rd("opt09", ["session", "symbol", "dev_part", "flag", "cand", "valid", "optv", "list", "in_E950", "anchor"])
    u = rd("universe09", ["session", "symbol", "dev_part", "flag"])
    oc = rd("outcomes09", ["session", "symbol", "y"])
    if a.block == "dev":
        t, o, u = t[t.dev_part == "score"], o[o.dev_part == "score"], u[u.dev_part == "score"]
    lo, hi = fz["blocks"][a.block]
    for name, f in (("trades", t), ("opt", o), ("universe", u)):
        assert f.session.min() >= lo and f.session.max() <= hi, (name, f.session.min(), f.session.max())
        assert not ((f.session >= LOCK[0]) & (f.session <= LOCK[1])).any(), "locked block"
    assert (t.which == "main").all() and not t.duplicated(["session", "symbol"]).any()
    assert not ((t.m_e_call[t.entry_ok] < 21) | (t.m_e_put[t.entry_ok] < 21)).any(), "entry before 09:51"
    sessions_all = sorted(u.session.unique())
    t = t[t.in_E950].copy()                 # SPY / QQQ stay when they are in E950 (legit controls)
    t["tier"] = t.tier.astype(str)
    # the mirror (C6): sell the same straddle, the same cost charged against the seller
    for tag in ("x", "c"):
        cost_pct = t[f"{tag}_ret_gross"] - t[f"{tag}_ret_cm"]
        t[f"{tag}_short_cm"] = -t[f"{tag}_ret_gross"] - cost_pct
        t[f"{tag}_short_tight"] = -t[f"{tag}_ret_gross"] - (t[f"{tag}_ret_gross"] - t[f"{tag}_ret_tight"])
    t["x_costpct_cm"] = t.x_ret_gross - t.x_ret_cm

    print(f"Educational only — not financial advice\nKH-09 lane C (TRADE), block = {a.block}: "
          f"{len(sessions_all)} sessions {sessions_all[0]}..{sessions_all[-1]}")
    print("Bar study (2-year history bars + Live session bars + Alpaca option bars); engine: KH-09 option-bar "
          "straddle event study with the options_1206 cost model (12-04 spread snapshot = assumption). "
          "Prior: options as an MCF overlay 0 of 206 cells. MCF trades stock: a measurement, never a setup.")

    # ---- controls: independent rebuild, compared with the builder's file ----
    ctr = rebuild_trade_controls(t, fz)
    fb = ctr_file[ctr_file.matcher == "trade"][["session", "symbol", "ctrl_rank", "ctrl_symbol"]]
    mm = ctr[["session", "symbol", "ctrl_rank", "ctrl_symbol"]].merge(fb, how="outer", indicator=True)
    n_mis = int((mm._merge != "both").sum())
    print(f"\ntrade controls rebuilt: {len(ctr)} pairs; builder file {len(fb)}; pairs not in both = {n_mis}")

    c1 = t[t.flag & t.abc & t.x_ok]
    c2 = t[t.flag & t.x_ok & t["list"].isin(fz["cells"]["C2"]["lists"])]
    c3 = t[t.flag & t.abc & t.c_ok]
    c4 = c1[c1.D == 0]
    ctl_sym = ctr[["session", "ctrl_symbol"]].drop_duplicates().rename(columns={"ctrl_symbol": "symbol"})
    ctl = t.merge(ctl_sym, on=["session", "symbol"], how="inner")          # the matched control straddles (unique)
    unf = t[t.unflag & t.abc & t.x_ok]

    # ---- MDE line first (PREREG section 6: from the control straddles) ----
    g = ctl.groupby("session").x_ret_cm.mean()
    mde = 2.49 * g.std(ddof=1) / math.sqrt(len(g))
    g2 = c1.groupby("session").x_ret_cm.mean()
    print(f"MDE (2.49 x sd / sqrt(sessions)): control straddles sd {g.std(ddof=1):.1f} over {len(g)} sessions -> "
          f"{mde:.1f} points of premium; with the C1 rows' own sd {g2.std(ddof=1):.1f} over {len(g2)} -> "
          f"{2.49 * g2.std(ddof=1) / math.sqrt(len(g2)):.1f}")

    # ---- gated ----
    stats(c1, "x_ret_cm", "C1 long straddle, L50 x lists A-C, 09:51+ -> close, after cost model", "registered")
    d5 = diff_frame(c1, ctr, t, "x_ret_cm")
    d5k, left = min_names(d5, int(fz["cells"]["C5"]["min_names_per_session"]))
    stats(d5k, "diff", "C5 selection edge: C1 - matched unflagged controls (sessions with >= 3 names)",
          "registered", note=f"sessions left out for < 3 names: {left}; C1 trades without a control: "
          f"{len(c1) - len(d5)} of {len(c1)}")
    stats(d5, "diff", "C5-all the same, every session with >= 1 name (other reading of the 3-name rule)",
          "post-hoc", note="labelled before any return was read; cannot carry T3")
    # ---- descriptive ----
    stats(c2, "x_ret_cm", "C2 flagged, all names with a spread row (lists A-D)", "registered")
    stats(c3, "c_ret_cm", "C3 exit 11:20-11:29 (L50 x A-C)", "registered")
    stats(c4, "x_ret_cm", "C4 same-day expiry only (L50 x A-C)", "registered")
    r6 = stats(c1, "x_short_cm", "C6 mirror: SELL the C1 straddle, costs against the seller", "registered")
    if len(c1):
        w = c1.loc[c1.x_short_cm.idxmin()]
        r6["note"] = (f"worst name {w.symbol} {w.session} {w.x_short_cm:.0f}% of premium; worst day "
                      f"{r6['worst_day']:.0f}%; undefined risk, never proposed")
    stats(c1, "x_ret_tight", "C7 C1 on the tight cost line (comparison only)", "registered")
    N_CONFIG["registered"] += 1                                             # K1 (funnel) below
    # ---- levels beside (not configurations: same cells, other cost line or the control side) ----
    lv = dict(kind="level", count=False)
    stats(c1, "x_ret_gross", "C1 before costs", **lv)
    stats(c1, "x_costpct_cm", "C1 cost charged, % of premium (cost model)", **lv)
    stats(ctl, "x_ret_cm", "matched control straddles (unique), after cost model", **lv)
    stats(ctl, "x_ret_gross", "matched control straddles, before costs", **lv)
    stats(ctl, "x_ret_tight", "matched control straddles, tight", **lv)
    stats(ctl, "x_short_cm", "matched control straddles, SOLD, after cost model", **lv)
    stats(unf, "x_ret_cm", "all unflagged A-C straddles, after cost model", **lv)
    stats(d5, "x_ret_cm", "C5 flagged side (trades with a control)", **lv)
    stats(d5, "ctrl", "C5 control side (mean of each trade's controls)", **lv)
    d5g = diff_frame(c1, ctr, t, "x_ret_gross")
    stats(min_names(d5g, 3)[0], "diff", "C5 before costs (>= 3 names)", **lv)
    stats(d5g, "diff", "C5-all before costs", **lv)
    stats(c2, "x_ret_gross", "C2 before costs", **lv)
    stats(c2, "x_ret_tight", "C2 tight", **lv)
    stats(c3, "c_ret_gross", "C3 before costs", **lv)
    stats(c3, "c_ret_tight", "C3 tight", **lv)
    stats(ctl[ctl.c_ok], "c_ret_cm", "matched control straddles, 11:30 exit, after cost model", **lv)
    stats(c4, "x_ret_gross", "C4 before costs", **lv)
    stats(ctl[ctl.D == 0], "x_ret_cm", "matched control straddles, same-day expiry, after cost model", **lv)
    stats(c1, "x_short_tight", "C6 mirror on the tight line", **lv)
    # ---- bar tier (rule T4; one tier only on DEV) ----
    for tier in sorted(t.tier.unique()):
        stats(c1[c1.tier == tier], "x_ret_cm", f"C1 tier {tier}", **lv)
        stats(d5k[d5k.tier == tier], "diff", f"C5 tier {tier} (>= 3 names)", **lv)
        stats(d5[d5.tier == tier], "diff", f"C5-all tier {tier}", **lv)

    res = pd.DataFrame(ROWS)
    cols = ["row", "kind", "n", "sessions", "mean", "wo_best_day", "wo_top2_days", "best_day_share", "day_t",
            "carry_t", "worst_day", "green_days", "pooled_mean", "pooled_median", "win_share", "note"]
    pd.set_option("display.width", 250, "display.max_colwidth", 90, "display.max_rows", 200)
    print("\nAll values in % of entry premium (differences in points). mean = mean of per-session means.")
    print(res[cols[:-1]].to_string(index=False, float_format=lambda v: f"{v:.2f}"))
    for r in ROWS:
        if r["note"]:
            print(f"  note [{r['row'][:30]}]: {r['note']}")

    # ---- K1 coverage funnel a session ----
    y = oc[oc.y == True][["session", "symbol"]].assign(y=True)  # noqa: E712
    f = u[["session", "symbol", "flag"]].merge(
        o[["session", "symbol", "cand", "valid", "list"]], on=["session", "symbol"], how="left").merge(
        t[["session", "symbol", "entry_ok", "x_ok"]], on=["session", "symbol"], how="left").merge(
        y, on=["session", "symbol"], how="left")
    for c_ in ("cand", "valid", "entry_ok", "x_ok", "y"):
        f[c_] = f[c_].fillna(False).astype(bool)
    f["abc"] = f["list"].isin(["A", "B", "C"])
    steps = [("L50", f.flag), ("weekly-capable", f.flag & f.cand), ("valid 09:50 straddle", f.flag & f.valid),
             ("valid + lists A-C", f.flag & f.valid & f.abc),
             ("valid + A-C + entry print", f.flag & f.valid & f.abc & f.entry_ok),
             ("valid + A-C + exit", f.flag & f.valid & f.abc & f.x_ok),
             ("C1 as traded: A-C + exit (valid not required)", f.flag & f.abc & f.x_ok)]
    k1 = []
    for name, m in steps:
        per = f[m].groupby("session").size().reindex(sessions_all, fill_value=0)
        mv = f[m & f.y].groupby("session").size().reindex(sessions_all, fill_value=0)
        k1.append({"step": name, "names": int(m.sum()), "median_a_session": float(per.median()),
                   "sessions_with_any": int((per > 0).sum()), "catalogue_movers": int((m & f.y).sum()),
                   "movers_a_session": float(mv.mean())})
    allm = int(f.y.sum())
    k1.append({"step": "all catalogue movers in E950 (any rank)", "names": allm, "median_a_session": np.nan,
               "sessions_with_any": len(sessions_all), "catalogue_movers": allm,
               "movers_a_session": allm / len(sessions_all)})
    for name, m in (("movers: weekly-capable", f.y & f.cand), ("movers: valid straddle", f.y & f.valid),
                    ("movers: valid + A-C", f.y & f.valid & f.abc), ("movers: A-C + exit", f.y & f.abc & f.x_ok)):
        k1.append({"step": name, "names": int(m.sum()), "median_a_session": np.nan,
                   "sessions_with_any": int(f[m].session.nunique()), "catalogue_movers": int(m.sum()),
                   "movers_a_session": float(m.sum()) / len(sessions_all)})
    k1 = pd.DataFrame(k1)
    print("\nK1 coverage funnel (counts):")
    print(k1.to_string(index=False, float_format=lambda v: f"{v:.2f}"))
    ek = c1.x_kind.value_counts().to_dict()
    ent = t[t.flag & t.abc]
    print(f"C1 exits by kind: {ek}; A-C flagged candidates {len(ent)}, entry print {int(ent.entry_ok.sum())}, "
          f"exit {int(ent.x_ok.sum())}")

    print(f"\nconfigurations in this script: registered {N_CONFIG['registered']} (C1, C5, C2, C3, C4, C6, C7, K1), "
          f"post-hoc {N_CONFIG['post-hoc']} (C5-all); rows of kind 'level' are the same cells on another cost "
          f"line / the control side / by tier, not new configurations")
    bar = fz["t_bar"][a.block]
    g = lambda row: next(r for r in ROWS if r["row"].startswith(row))  # noqa: E731
    r1, r5 = g("C1 long"), g("C5 selection")
    print(f"t bar on this block: {bar}.  C1 mean {r1['mean']:+.2f}% day t {r1['day_t']:+.2f} carry t "
          f"{r1['carry_t']:+.2f};  C5 {r5['mean']:+.2f} pts day t {r5['day_t']:+.2f} carry t {r5['carry_t']:+.2f}")

    res[cols].to_csv(os.path.join(out, f"C_{a.block}_rows.csv"), index=False)
    k1.to_csv(os.path.join(out, f"C_{a.block}_funnel.csv"), index=False)
    json.dump({"block": a.block, "sessions": len(sessions_all), "configs": N_CONFIG, "mde_points": mde,
               "control_pairs_rebuilt": len(ctr), "control_pairs_file": len(fb), "control_pairs_mismatch": n_mis,
               "frozen_sha256": hashlib.sha256(open(FROZEN, "rb").read()).hexdigest(),
               "script_sha256": hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest(),
               "rows": json.loads(res[cols].to_json(orient="records"))},
              open(os.path.join(out, f"C_{a.block}.json"), "w"), indent=1)


if __name__ == "__main__":
    sys.exit(main())
